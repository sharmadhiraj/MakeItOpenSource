import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

__version__ = "1.0.0"
API_URL = "https://api.github.com/user/repos"


class MiosError(Exception):
    pass


def find_token():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    try:
        from config import access_token
        if access_token and access_token != "your_personal_access_token":
            return access_token
    except ImportError:
        pass
    try:
        result = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except OSError:
        pass
    raise MiosError("No GitHub token found. Set GITHUB_TOKEN, add it to config.py, or run gh auth login.")


def create_repo(token, name, description, private):
    body = json.dumps({"name": name, "description": description, "private": private}).encode()
    request = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "MakeItOpenSource",
    })
    try:
        with urllib.request.urlopen(request) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise MiosError(describe_error(error))
    except urllib.error.URLError as error:
        raise MiosError("Could not reach GitHub: " + str(error.reason))


def describe_error(error):
    try:
        data = json.loads(error.read().decode())
    except (ValueError, OSError):
        return "GitHub returned HTTP " + str(error.code)
    details = "; ".join(str(e.get("message", e)) for e in data.get("errors", []))
    return "GitHub: " + data.get("message", "HTTP " + str(error.code)) + (" (" + details + ")" if details else "")


def has_remote(name="origin"):
    return subprocess.run(["git", "remote", "get-url", name], capture_output=True).returncode == 0


def connect_git(clone_url, push):
    if not os.path.isdir(".git"):
        subprocess.run(["git", "init"], check=True)
    if not has_remote():
        subprocess.run(["git", "remote", "add", "origin", clone_url], check=True)
    else:
        print("Remote origin already exists, left unchanged.")
    if push:
        subprocess.run(["git", "push", "-u", "origin", "HEAD"], check=True)


def ask(prompt):
    return input(prompt).strip()


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="mios", description="Create a public GitHub repository from the current folder.")
    parser.add_argument("quick", nargs="?", choices=["q"], help="use the folder name, no description, connect git")
    parser.add_argument("-n", "--name", help="repository name (default: folder name)")
    parser.add_argument("-d", "--description", default=None, help="repository description")
    parser.add_argument("--private", action="store_true", help="create a private repository")
    parser.add_argument("-y", "--yes", action="store_true", help="do not ask, connect git")
    parser.add_argument("--push", action="store_true", help="push the current branch after connecting")
    return parser.parse_args(argv)


def run(argv):
    args = parse_args(argv)
    print("Welcome to Make It Open Source")
    folder = os.path.basename(os.getcwd())
    unattended = bool(args.quick or args.yes)
    name = args.name or folder
    description = args.description or ""
    if not unattended:
        if not args.name:
            name = ask("Please enter repository name (default " + folder + "): ") or folder
        if args.description is None:
            description = ask("Enter repository description (optional): ")
    token = find_token()
    print("Creating repo for " + name)
    repo = create_repo(token, name, description, args.private)
    print(repo["name"] + " created successfully: " + repo["html_url"])
    if unattended or ask("Init git project & connect to remote (y or n)? ").lower() == "y":
        connect_git(repo["clone_url"], args.push)
    print("Thank You !")


def main():
    try:
        run(sys.argv[1:])
    except MiosError as error:
        print(error)
        sys.exit(1)
    except subprocess.CalledProcessError as error:
        print("Command failed: " + " ".join(error.cmd))
        sys.exit(error.returncode)
    except (KeyboardInterrupt, EOFError):
        sys.exit(130)


if __name__ == "__main__":
    main()
