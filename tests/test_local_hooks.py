"""Test installed hooks with a throwaway local remote and linked checkout."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest


class GitHookTests(unittest.TestCase):
    def test_only_checked_commits_can_be_pushed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            repo = base / "developer's clone"
            linked = base / "linked"
            remote = base / "remote.git"
            repo.mkdir()
            env = {
                **os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            }

            def run(*args: str, cwd: Path = repo, reject: str = "") -> None:
                result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
                output = result.stdout + result.stderr
                if reject:
                    self.assertNotEqual(result.returncode, 0, output)
                    self.assertIn(reject, output)
                else:
                    self.assertEqual(result.returncode, 0, output)

            run("git", "init", "-q", "-b", "main")
            run("git", "init", "-q", "--bare", str(remote))
            tests = Path(__file__).resolve().parent
            shutil.copytree(tests / "hooks", repo / "tests/hooks")
            shutil.copy(tests / "install-hooks.sh", repo / "tests")
            (repo / "tests/validate.sh").write_text("exit 0\n")
            run("git", "add", ".")
            run("git", "commit", "-qm", "valid")
            run("bash", "tests/install-hooks.sh")
            run("git", "worktree", "add", "-q", "--detach", str(linked), "HEAD")
            (linked / "tests/hooks/pre-push").write_text("exit 0\n")
            (linked / "tests/validate.sh").write_text("exit 1\n")
            push = ("git", "push", str(remote), "HEAD:refs/heads/checked")
            run(*push, cwd=linked, reject="Unchecked push")
            run("git", "local-check", cwd=linked)
            run(*push)
            (repo / "tests/validate.sh").write_text("exit 1 \n")
            run("git", "add", ".")
            run("git", "commit", "-qm", "whitespace", reject="trailing whitespace")
            (repo / "tests/validate.sh").write_text("echo validation-failed; exit 1\n")
            run("git", "commit", "-qam", "invalid")
            run("git", "local-check", reject="validation-failed")
            run(*push, reject="Unchecked push")
            run("git", "push", str(remote), ":refs/heads/checked")
