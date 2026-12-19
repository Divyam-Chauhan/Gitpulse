import tempfile
import unittest
from pathlib import Path

from git import Actor, Repo

from git_parser import GitParser
from main import build_git_data


class NewRepositoryTests(unittest.TestCase):
    def test_refresh_before_and_after_the_first_commit(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name)
        with Repo.init(path) as repo:
            parser = GitParser(path)
            with parser.repo:
                data = build_git_data(parser, path)
                self.assertEqual(data.last_commit["message"], "No commits yet")
                self.assertEqual(data.recent_commits, [])
                self.assertEqual(data.today_changes, [])
                self.assertEqual(data.status, {"staged": 0, "unstaged": 0, "untracked": 0})

                (path / "first.txt").write_text("first")
                repo.index.add(["first.txt"])
                (path / "other.txt").write_text("untracked")
                data = build_git_data(parser, path)
                self.assertEqual(data.status, {"staged": 1, "unstaged": 0, "untracked": 1})

                actor = Actor("Test", "test@example.com")
                repo.index.commit("First commit", author=actor, committer=actor)
                data = build_git_data(parser, path)
                self.assertEqual(data.last_commit["message"], "First commit")
                self.assertEqual(len(data.recent_commits), 1)
                self.assertEqual(data.status["staged"], 0)
