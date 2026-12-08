import io
import json
import os
import tempfile
import unittest
import urllib.error
from unittest import mock

import mios


class FindTokenTest(unittest.TestCase):
    def test_environment_wins(self):
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "env-token"}):
            self.assertEqual(mios.find_token(), "env-token")

    def test_gh_fallback(self):
        result = mock.Mock(returncode=0, stdout="gh-token\n")
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.dict("sys.modules", {"config": None}), \
                mock.patch("subprocess.run", return_value=result):
            self.assertEqual(mios.find_token(), "gh-token")

    def test_missing_token(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.dict("sys.modules", {"config": None}), \
                mock.patch("subprocess.run", side_effect=OSError):
            with self.assertRaises(mios.MiosError):
                mios.find_token()


class CreateRepoTest(unittest.TestCase):
    def test_sends_bearer_header_and_body(self):
        response = mock.MagicMock()
        response.__enter__.return_value = io.BytesIO(b'{"name": "x", "clone_url": "u", "html_url": "h"}')
        with mock.patch("urllib.request.urlopen", return_value=response) as urlopen:
            repo = mios.create_repo("tok", "x", "desc", True)
        request = urlopen.call_args[0][0]
        self.assertEqual(request.get_header("Authorization"), "Bearer tok")
        self.assertNotIn("access_token", request.full_url)
        self.assertEqual(json.loads(request.data), {"name": "x", "description": "desc", "private": True})
        self.assertEqual(repo["name"], "x")

    def test_error_message(self):
        body = io.BytesIO(json.dumps({"message": "Repository creation failed.",
                                      "errors": [{"message": "name already exists on this account"}]}).encode())
        error = urllib.error.HTTPError("u", 422, "x", {}, body)
        with mock.patch("urllib.request.urlopen", side_effect=error):
            with self.assertRaises(mios.MiosError) as raised:
                mios.create_repo("t", "x", "", False)
        self.assertIn("name already exists", str(raised.exception))


class ConnectGitTest(unittest.TestCase):
    def run_in_temp(self, make_git, remote_exists, push=False):
        with tempfile.TemporaryDirectory() as folder:
            previous = os.getcwd()
            os.chdir(folder)
            try:
                if make_git:
                    os.mkdir(".git")
                with mock.patch("mios.has_remote", return_value=remote_exists), \
                        mock.patch("subprocess.run") as run:
                    mios.connect_git("url", push)
                return [call[0][0] for call in run.call_args_list]
            finally:
                os.chdir(previous)

    def test_fresh_folder(self):
        self.assertEqual(self.run_in_temp(False, False), [["git", "init"], ["git", "remote", "add", "origin", "url"]])

    def test_existing_repo_and_remote_untouched(self):
        self.assertEqual(self.run_in_temp(True, True), [])

    def test_push(self):
        self.assertEqual(self.run_in_temp(True, True, push=True), [["git", "push", "-u", "origin", "HEAD"]])


class ParseArgsTest(unittest.TestCase):
    def test_quick_and_flags(self):
        args = mios.parse_args(["q", "--private", "-d", "hi"])
        self.assertEqual((args.quick, args.private, args.description), ("q", True, "hi"))


if __name__ == "__main__":
    unittest.main()
