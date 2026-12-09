"""Tests for the workflow installer (setup/setup.py) and the manifest it reads (setup/manifest.json)."""
import ast
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "setup/setup.py"
sys.path.insert(0, str(ROOT / "setup"))
sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folders
from setup import glob_pattern  # noqa: E402

MANIFEST = {
    "ship": [".claude/skills/**"],
    "claude_md_sections": ["Golden rules"],
    "gitignore": ["!.claude/", ".claude/worktrees/"],
    "templates": [".claude/skills/kb/assets/*.md"],
    "repo_only": ["CLAUDE.md", "docs/**", "setup/**"],
}
CLAUDE = "# Workflow\n\n## Golden rules\n1. One.\n2. Two.\n\n## Knowledge base\nKB.\n"
RULES = "".join(f"line {i}\n" for i in range(1, 10))


def tracked():
    return subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True,
                          check=True).stdout.split("\n")[:-1]


def matches(globs, path):
    return any(glob_pattern(g).match(path) for g in globs)


class ManifestTest(unittest.TestCase):
    manifest = json.loads((ROOT / "setup/manifest.json").read_text())

    def test_every_tracked_file_is_shipped_or_repo_only(self):
        for path in tracked():
            ship, repo = matches(self.manifest["ship"], path), matches(self.manifest["repo_only"], path)
            self.assertTrue(ship != repo, f"{path}: in ship {ship}, in repo_only {repo}; it must be in exactly one")

    def test_templates_are_shipped(self):
        files = tracked()
        for glob in self.manifest["templates"]:
            found = [p for p in files if glob_pattern(glob).match(p)]
            self.assertTrue(found, f"template glob {glob} matches no file")
            for path in found:
                self.assertTrue(matches(self.manifest["ship"], path), f"template {path} is not shipped")

    def test_skill_imports_leave_no_pycache(self):
        """Installed projects track .claude/ and don't ignore __pycache__/, so a shipped script sets
        sys.dont_write_bytecode before importing another skill script."""
        modules = {p.stem for p in ROOT.glob(".claude/skills/*/scripts/*.py")}
        files = [ROOT / p for p in tracked() if p.endswith(".py") and matches(self.manifest["ship"], p)]
        for path in files + [SETUP]:
            tree = ast.parse(path.read_text())
            flags = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assign)
                     and any(ast.unparse(t) == "sys.dont_write_bytecode" for t in n.targets)
                     and isinstance(n.value, ast.Constant) and n.value.value is True]
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                    names = [node.module.split(".")[0]]
                else:
                    continue
                for name in set(names) & modules:
                    self.assertTrue(any(line < node.lineno for line in flags),
                                    f"{path.relative_to(ROOT)}:{node.lineno} imports {name} "
                                    "before sys.dont_write_bytecode = True")


class SetupCase(unittest.TestCase):
    """A workflow repo (src) with one commit, and an empty project (target) with one commit. Both are
    built once per class and copied into each test's own folder."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        proto = cls.__new__(cls)  # the instance helpers, without a test method
        proto.root = cls.template = Path(os.path.realpath(tmp.name))
        proto.src, proto.target = proto.root / "src", proto.root / "target"
        for repo in (proto.src, proto.target):
            proto.git(proto.root, "init", "-q", "-b", "main", str(repo))
            proto.git(repo, "config", "user.email", "test@example.com")
            proto.git(repo, "config", "user.name", "Test")
        proto.git(proto.src, "remote", "add", "origin", "https://github.com/someone/workflow.git")
        proto.write(proto.target, "README.md", "project\n")
        proto.commit(proto.target, "init")
        cls.base = proto.make_source(proto.base_files())

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(os.path.realpath(tmp.name))
        self.src, self.target = self.root / "src", self.root / "target"
        for name in ("src", "target"):
            shutil.copytree(self.template / name, self.root / name, symlinks=True)

    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout

    def write(self, cwd, name, text):
        path = Path(cwd) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def base_files(self):
        return {
            "setup/manifest.json": json.dumps(MANIFEST, indent=2),
            "CLAUDE.md": CLAUDE,
            ".claude/skills/a/SKILL.md": "a\n",
            ".claude/skills/a/rules.md": RULES,
            ".claude/skills/a/old.md": "old\n",
            ".claude/skills/kb/assets/status.md": "status template\n",
            "docs/kb/decisions/foundation.md": "# Foundation\n\n## D-001: First\n\n## D-002: Second\n",
        }

    def make_source(self, files):
        for name, text in files.items():
            self.write(self.src, name, text)
        self.write(self.src, ".claude/skills/a/scripts/a_hook.py", "print('hook')\n")
        (self.src / ".claude/skills/a/scripts/a_hook.py").chmod(0o755)
        return self.commit(self.src, "init")

    def read(self, name):
        return (self.target / name).read_text()

    def commit(self, repo, message):
        self.git(repo, "add", "-A", "--force")  # a global gitignore may exclude .claude/
        self.git(repo, "commit", "-qm", message)
        return self.git(repo, "rev-parse", "HEAD").strip()

    def land(self, number, title, files=None, delete=()):
        """A pull request merged into the source's main the way GitHub does it."""
        branch = f"pr-{number}"
        self.git(self.src, "switch", "-q", "-c", branch)
        for name, text in (files or {}).items():
            self.write(self.src, name, text)
        for name in delete:
            self.git(self.src, "rm", "-q", name)
        self.commit(self.src, title)
        self.git(self.src, "switch", "-q", "main")
        self.git(self.src, "merge", "-q", "--no-ff", "-m", f"Merge pull request #{number} from someone/{branch}",
                 "-m", title, branch)

    def setup(self, mode, clone=None, target=None):
        return subprocess.run([sys.executable, "-I", str(SETUP), mode, str(clone or self.src),
                               str(target or self.target)], capture_output=True, text=True)

    def snapshot(self):
        return {str(p.relative_to(self.target)): p.read_bytes() for p in self.target.rglob("*")
                if p.is_file() and ".git" not in p.relative_to(self.target).parts}


class InstallTest(SetupCase):
    def test_install_into_an_empty_repo(self):
        r = self.setup("install")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "a\n")
        self.assertTrue(os.access(self.target / ".claude/skills/a/scripts/a_hook.py", os.X_OK))
        self.assertFalse((self.target / "docs").exists())
        self.assertFalse((self.target / "setup").exists())
        self.assertEqual(self.read("CLAUDE.md"), "## Golden rules\n1. One.\n2. Two.\n")
        self.assertEqual(self.read(".gitignore"), "!.claude/\n.claude/worktrees/\n")
        record = json.loads(self.read(".claude/workflow.json"))
        self.assertEqual(record["source"], "https://github.com/someone/workflow.git")
        self.assertEqual(record["commit"], self.base)

    def test_install_on_an_installed_project_is_refused(self):
        self.setup("install")
        before = self.snapshot()
        r = self.setup("install")
        self.assertEqual(r.returncode, 2)
        self.assertIn("already installed here", r.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_a_file_that_is_not_utf8_stops_before_any_copy(self):
        (self.target / "CLAUDE.md").write_bytes(b"caf\xe9\n")
        r = self.setup("install")
        self.assertEqual(r.returncode, 2)
        self.assertIn("CLAUDE.md is not UTF-8", r.stderr)
        self.assertFalse((self.target / ".claude").exists())

    def test_the_section_goes_before_the_first_section(self):
        cases = {  # the project's CLAUDE.md -> after install
            "# Project\n\nIntro.\n\n## Commands\nnpm test\n":
                "# Project\n\nIntro.\n\n## Golden rules\n1. One.\n2. Two.\n\n## Commands\nnpm test\n",
            "# Project\n\nIntro.\n": "# Project\n\nIntro.\n\n## Golden rules\n1. One.\n2. Two.\n",
            "Intro.\n\n## Commands\n": "Intro.\n\n## Golden rules\n1. One.\n2. Two.\n\n## Commands\n",
        }
        for before, after in cases.items():
            with self.subTest(before=before):
                self.write(self.target, "CLAUDE.md", before)
                (self.target / ".claude/workflow.json").unlink(missing_ok=True)  # each case installs afresh
                self.setup("install")
                self.assertEqual(self.read("CLAUDE.md"), after)

    def test_sections_keep_the_manifest_order(self):
        manifest = MANIFEST | {"claude_md_sections": ["Golden rules", "Model and effort"]}
        claude = CLAUDE.replace("## Knowledge base", "## Model and effort\nTable.\n\n## Knowledge base")
        self.land(2, "Two sections", {"setup/manifest.json": json.dumps(manifest), "CLAUDE.md": claude})
        self.write(self.target, "CLAUDE.md", "# Project\n\nIntro.\n\n## Commands\nnpm test\n")
        self.assertEqual(self.setup("install").returncode, 0)
        self.assertEqual(self.read("CLAUDE.md"), "# Project\n\nIntro.\n\n## Golden rules\n1. One.\n2. Two.\n\n"
                         "## Model and effort\nTable.\n\n## Commands\nnpm test\n")

    def test_a_differing_file_and_section_are_listed_and_kept(self):
        self.write(self.target, ".claude/skills/a/SKILL.md", "mine\n")
        self.write(self.target, "CLAUDE.md", "# Project\n\n## Golden rules\nMine.\n")
        r = self.setup("install")
        self.assertEqual(r.returncode, 1)
        self.assertIn("needs you:\n", r.stdout)
        self.assertIn("- .claude/skills/a/SKILL.md: the project has a different file", r.stdout)
        self.assertIn("- CLAUDE.md: the project's 'Golden rules' section differs", r.stdout)
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "mine\n")
        self.assertEqual(self.read("CLAUDE.md"), "# Project\n\n## Golden rules\nMine.\n")

    def test_gitignore_lines_are_not_doubled(self):
        self.write(self.target, ".gitignore", "node_modules\n!.claude/")
        self.setup("install")
        self.assertEqual(self.read(".gitignore"), "node_modules\n!.claude/\n.claude/worktrees/\n")

    def test_a_one_line_file_without_a_newline_is_not_converted_to_crlf(self):
        self.write(self.target, ".gitignore", "node_modules")
        self.setup("install")
        self.assertNotIn("\r", self.read(".gitignore"))

    def test_the_clones_working_folder_is_ignored(self):
        self.write(self.src, ".claude/skills/a/SKILL.md", "uncommitted change\n")
        self.write(self.src, ".claude/skills/a/extra.md", "untracked\n")
        self.setup("install")
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "a\n")
        self.assertFalse((self.target / ".claude/skills/a/extra.md").exists())

    def test_a_source_commit_without_a_manifest_is_refused(self):
        self.git(self.src, "rm", "-q", "setup/manifest.json")
        self.commit(self.src, "no manifest")
        r = self.setup("install")
        self.assertEqual(r.returncode, 2)
        self.assertIn("has no setup/manifest.json", r.stderr)
        self.assertFalse((self.target / ".claude/skills/a/SKILL.md").exists())

    def test_a_symbolic_link_out_of_the_project_is_refused(self):
        outside = self.root / "outside"
        outside.mkdir()
        (self.target / ".claude").mkdir()
        (self.target / ".claude/skills").symlink_to(outside)
        r = self.setup("install")
        self.assertEqual(r.returncode, 2)
        self.assertIn(".claude/skills/a/SKILL.md leads outside", r.stderr)
        self.assertEqual(list(outside.iterdir()), [])

    def test_a_symbolic_link_inside_the_project_is_followed(self):
        self.write(self.target, "AGENTS.md", "# Project\n")
        (self.target / "CLAUDE.md").symlink_to("AGENTS.md")
        self.assertEqual(self.setup("install").returncode, 0)
        self.assertEqual(self.read("AGENTS.md"), "# Project\n\n## Golden rules\n1. One.\n2. Two.\n")

    def test_errors(self):
        plain = self.root / "plain"
        plain.mkdir()
        r = self.setup("install", target=plain)
        self.assertEqual(r.returncode, 2)
        self.assertIn("is not a git repo", r.stderr)
        empty = self.root / "empty"
        self.git(self.root, "init", "-q", str(empty))
        r = self.setup("install", clone=empty)
        self.assertEqual(r.returncode, 2)
        self.assertIn("has no commits", r.stderr)


class UpdateTest(SetupCase):
    def setUp(self):
        super().setUp()
        r = self.setup("install")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_up_to_date(self):
        r = self.setup("update")
        self.assertEqual((r.returncode, r.stdout), (0, "up to date\n"))

    def test_missing_record_or_unknown_base(self):
        (self.target / ".claude/workflow.json").unlink()
        r = self.setup("update")
        self.assertEqual(r.returncode, 2)
        self.assertIn("workflow.json is missing", r.stderr)
        self.write(self.target, ".claude/workflow.json", json.dumps({"commit": "1" * 40}))
        r = self.setup("update")
        self.assertEqual(r.returncode, 2)
        self.assertIn("the clone has no commit", r.stderr)

    def test_changelog(self):
        self.land(7, "Change the a skill", {".claude/skills/a/SKILL.md": "a2\n",
                                            "docs/kb/decisions/foundation.md": "# Foundation\n\n## D-001: First\n\n"
                                            "## D-003: Third\n\n<!--\n## D-004: Commented out\n-->\n"})
        self.land(8, "Only docs", {"docs/kb/status.md": "status\n"})
        self.land(9, "Change the golden rules", {"CLAUDE.md": CLAUDE.replace("Two.", "Two, changed.")})
        self.land(10, "Change only the KB section", {"CLAUDE.md": CLAUDE.replace("Two.", "Two, changed.")
                                                     .replace("KB.", "KB, changed.")})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("  PR #7: Change the a skill\n  PR #9: Change the golden rules\n", r.stdout)
        self.assertNotIn("Only docs", r.stdout)
        self.assertNotIn("Change only the KB section", r.stdout)
        self.assertNotIn("D-004", r.stdout)
        self.assertIn("decisions added:\n  D-003: Third\n", r.stdout)
        self.assertIn("decisions removed:\n  D-002: Second\n", r.stdout)
        self.assertNotIn("D-001", r.stdout)
        self.assertEqual(json.loads(self.read(".claude/workflow.json"))["commit"],
                         self.git(self.src, "rev-parse", "HEAD").strip())

    def test_files(self):
        self.write(self.target, ".claude/skills/a/rules.md", RULES.replace("line 1\n", "line 1, project\n"))
        self.write(self.target, ".claude/skills/a/old.md", "old, project\n")
        self.write(self.target, ".claude/skills/a/new2.md", "project's own\n")
        self.land(3, "Change files", {".claude/skills/a/SKILL.md": "a2\n",
                                      ".claude/skills/a/rules.md": RULES.replace("line 9\n", "line 9, upstream\n"),
                                      ".claude/skills/a/new.md": "new\n", ".claude/skills/a/new2.md": "new2\n"},
                  delete=[".claude/skills/a/old.md", ".claude/skills/kb/assets/status.md"])
        r = self.setup("update")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "a2\n")  # unchanged here: updated
        self.assertEqual(self.read(".claude/skills/a/rules.md"),  # changed apart: merged
                         RULES.replace("line 1\n", "line 1, project\n").replace("line 9\n", "line 9, upstream\n"))
        self.assertEqual(self.read(".claude/skills/a/new.md"), "new\n")  # added
        self.assertFalse((self.target / ".claude/skills/kb").exists())  # deleted, with its empty folders
        self.assertEqual(self.read(".claude/skills/a/old.md"), "old, project\n")  # deleted upstream, changed here
        self.assertEqual(self.read(".claude/skills/a/new2.md"), "project's own\n")
        self.assertIn("- .claude/skills/a/old.md: removed from the workflow, but the project changed it", r.stdout)
        self.assertIn("- .claude/skills/a/new2.md: new in the workflow, but the project has a different file", r.stdout)
        self.assertIn("merged .claude/skills/a/rules.md", r.stdout)

    def test_a_conflict_is_listed_with_markers(self):
        self.write(self.target, ".claude/skills/a/rules.md", RULES.replace("line 5\n", "line 5, project\n"))
        self.land(3, "Change rules", {".claude/skills/a/rules.md": RULES.replace("line 5\n", "line 5, upstream\n")})
        r = self.setup("update")
        self.assertEqual(r.returncode, 1)
        self.assertIn("- .claude/skills/a/rules.md: 1 conflict(s)", r.stdout)
        text = self.read(".claude/skills/a/rules.md")
        self.assertIn(f"<<<<<<< project\nline 5, project\n||||||| {self.base[:7]}\nline 5\n=======\n"
                      "line 5, upstream\n>>>>>>> ", text)

    def test_a_project_changed_file_upstream_left_alone_is_kept(self):
        self.write(self.target, ".claude/skills/a/SKILL.md", "mine\n")
        self.land(3, "Other change", {".claude/skills/a/new.md": "new\n"})
        self.assertEqual(self.setup("update").returncode, 0)
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "mine\n")

    def test_crlf_files_update_cleanly_and_keep_their_endings(self):
        (self.target / ".claude/skills/a/SKILL.md").write_bytes(b"a\r\n")
        (self.target / "CLAUDE.md").write_bytes(b"# Project\r\n\r\n## Golden rules\r\n1. One.\r\n2. Two.\r\n")
        self.land(3, "Change both", {".claude/skills/a/SKILL.md": "a2\n", "CLAUDE.md": CLAUDE.replace("One.", "One, new.")})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.target / ".claude/skills/a/SKILL.md").read_bytes(), b"a2\r\n")
        self.assertEqual((self.target / "CLAUDE.md").read_bytes(),
                         b"# Project\r\n\r\n## Golden rules\r\n1. One, new.\r\n2. Two.\r\n")

    def test_mixed_line_endings_are_not_flipped_to_crlf(self):
        mine = RULES.replace("line 1\n", "line 1, project\n").replace("line 1, project\n", "line 1, project\r\n")
        (self.target / ".claude/skills/a/rules.md").write_bytes(mine.encode())
        self.land(3, "Change rules", {".claude/skills/a/rules.md": RULES.replace("line 9\n", "line 9, upstream\n")})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.target / ".claude/skills/a/rules.md").read_bytes(),
                         mine.replace("line 9\n", "line 9, upstream\n").encode())

    def test_update_refuses_a_clone_that_lacks_the_installed_commit(self):
        self.git(self.src, "switch", "-q", "-c", "side")
        self.write(self.src, ".claude/skills/a/side.md", "side\n")
        side = self.commit(self.src, "side")
        self.git(self.src, "switch", "-q", "main")
        self.write(self.target, ".claude/workflow.json", json.dumps({"commit": side}))
        r = self.setup("update")
        self.assertEqual(r.returncode, 2)
        self.assertIn("HEAD does not contain the installed commit", r.stderr)

    def test_an_unexpected_error_exits_2(self):
        self.write(self.target, ".claude/workflow.json", "[]")
        r = self.setup("update")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Traceback (most recent call last)", r.stderr)
        self.assertIn("AttributeError: ", r.stderr)

    def test_the_changelog_lists_prs_that_touch_non_ascii_paths(self):
        self.land(3, "Umlaut", {".claude/skills/a/\u00fcber.md": "x\n"})
        r = self.setup("update")
        self.assertIn("  PR #3: Umlaut\n", r.stdout)

    def test_update_keeps_the_installed_date_and_a_new_gitignore_line_is_added(self):
        self.write(self.target, ".claude/workflow.json",
                   json.dumps(json.loads(self.read(".claude/workflow.json")) | {"installed": "2020-01-01"}))
        manifest = MANIFEST | {"gitignore": MANIFEST["gitignore"] + [".extra"]}
        self.land(3, "Ignore one more", {"setup/manifest.json": json.dumps(manifest)})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("(no pull requests changed shipped files)", r.stdout)
        self.assertIn("added to .gitignore: .extra", r.stdout)
        self.assertTrue(self.read(".gitignore").endswith("\n.extra\n"))
        record = json.loads(self.read(".claude/workflow.json"))
        self.assertEqual(record["installed"], "2020-01-01")
        self.assertEqual(record["updated"], datetime.date.today().isoformat())
        self.assertEqual(record["commit"], self.git(self.src, "rev-parse", "HEAD").strip())

    def test_a_mode_change_upstream(self):
        (self.src / ".claude/skills/a/scripts/a_hook.py").chmod(0o644)
        self.land(3, "Not executable")
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("made .claude/skills/a/scripts/a_hook.py not executable", r.stdout)
        self.assertFalse(os.access(self.target / ".claude/skills/a/scripts/a_hook.py", os.X_OK))

    def test_the_same_file_without_its_executable_bit(self):
        hook = self.target / ".claude/skills/a/scripts/a_hook.py"
        hook.chmod(0o644)
        self.land(3, "Other change", {".claude/skills/a/new.md": "new\n"})
        self.write(self.target, ".claude/skills/a/new.md", "new\n")
        (self.target / ".claude/skills/a/new.md").chmod(0o755)
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("made .claude/skills/a/new.md not executable", r.stdout)
        self.assertNotIn("a_hook.py", r.stdout)  # unchanged upstream: the project's bit stays
        (self.target / ".claude/workflow.json").unlink()
        r = self.setup("install")
        self.assertIn("made .claude/skills/a/scripts/a_hook.py executable", r.stdout)
        self.assertTrue(os.access(hook, os.X_OK))

    def test_a_section_dropped_from_the_manifest_keeps_its_changelog_line(self):
        self.land(3, "Change the golden rules", {"CLAUDE.md": CLAUDE.replace("One.", "One, changed.")})
        self.land(4, "Stop shipping the golden rules",
                  {"setup/manifest.json": json.dumps(MANIFEST | {"claude_md_sections": []})})
        r = self.setup("update")
        self.assertIn("  PR #3: Change the golden rules\n", r.stdout)
        self.assertIn("removed the CLAUDE.md 'Golden rules' section (removed from the workflow)", r.stdout)
        self.assertNotIn("## Golden rules", self.read("CLAUDE.md"))

    def test_a_new_section_goes_after_the_one_before_it(self):
        self.write(self.target, "CLAUDE.md", "# Project\n\n## Golden rules\n1. One.\n2. Two.\n\n## Mine\nx\n")
        manifest = MANIFEST | {"claude_md_sections": ["Golden rules", "Model and effort"]}
        claude = CLAUDE.replace("## Knowledge base", "## Model and effort\nTable.\n\n## Knowledge base")
        self.land(3, "Add a section", {"setup/manifest.json": json.dumps(manifest), "CLAUDE.md": claude})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read("CLAUDE.md"), "# Project\n\n## Golden rules\n1. One.\n2. Two.\n\n"
                         "## Model and effort\nTable.\n\n## Mine\nx\n")

    def test_golden_rules_section_merge(self):
        self.write(self.target, "CLAUDE.md", "# Project\n\n## Golden rules\n1. One.\n2. Two.\n3. Project's.\n\n## Mine\nx\n")
        self.land(3, "Reword rule one", {"CLAUDE.md": CLAUDE.replace("One.", "One, reworded.")})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read("CLAUDE.md"),
                         "# Project\n\n## Golden rules\n1. One, reworded.\n2. Two.\n3. Project's.\n\n## Mine\nx\n")

    def test_templates_changed_are_listed(self):
        self.land(3, "Template", {".claude/skills/kb/assets/status.md": "status template, changed\n"})
        r = self.setup("update")
        self.assertIn(f"  .claude/skills/kb/assets/status.md: git -C {self.src} diff {self.base[:7]} ", r.stdout)

    def test_a_hook_whose_script_is_removed_goes(self):
        script = '"$CLAUDE_PROJECT_DIR/.claude/skills/a/scripts/a_hook.py"'
        own = {"type": "command", "command": "./lint.sh"}
        settings = {"model": "opus", "hooks": {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": f"python3 {script}"}, own]}],
            "Stop": [{"hooks": [{"type": "command", "command": f"python3 {script} npm test"}]}]}}
        self.write(self.target, ".claude/settings.json", json.dumps(settings))
        self.land(3, "Drop the hook", delete=[".claude/skills/a/scripts/a_hook.py"])
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(self.read(".claude/settings.json")),
                         {"model": "opus", "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [own]}]}})
        self.assertIn("removed hook Stop: ", r.stdout)

    def test_settings_left_empty_are_deleted(self):
        hook = {"type": "command", "command": "python3 .claude/skills/a/scripts/a_hook.py"}
        self.write(self.target, ".claude/settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [hook]}]}}))
        self.land(3, "Drop the hook", delete=[".claude/skills/a/scripts/a_hook.py"])
        self.assertEqual(self.setup("update").returncode, 0)
        self.assertFalse((self.target / ".claude/settings.json").exists())

    def test_a_hook_whose_script_the_project_kept_stays(self):
        hook = {"type": "command", "command": "python3 .claude/skills/a/scripts/a_hook.py"}
        self.write(self.target, ".claude/settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [hook]}]}}))
        self.write(self.target, ".claude/skills/a/scripts/a_hook.py", "print('changed here')\n")
        self.land(3, "Drop the hook", delete=[".claude/skills/a/scripts/a_hook.py"])
        self.assertEqual(self.setup("update").returncode, 1)
        self.assertIn("a_hook.py", self.read(".claude/settings.json"))


class StateTableTest(SetupCase):
    """Every state an item can be in, for files and CLAUDE.md sections, in one update: the workflow
    adds, removes or changes it (base, new), and the project has none, the base's, the new one or its
    own. The rule for each: the project's change is never lost without a needs-you line, a project that
    had the base gets the new one, and a project that already has the new one gets no line at all."""

    CASES = [(b, n, p) for b, n in ((None, "A"), ("A", None), ("A", "B")) for p in (None, "A", "B", "C")]

    def names(self, kind):
        return [f"{kind}{i:02d}" for i in range(len(self.CASES))]

    def claude(self, values):
        return "# Workflow\n\n" + "".join(f"## {name}\n{v}\n\n" for name, v in values if v)

    def side(self, i):
        """(files, CLAUDE.md) of the workflow at the base (i=0) or the new commit (i=1)."""
        rows = [(case[i], f, s) for case, f, s in zip(self.CASES, self.names("file"), self.names("sect"))]
        files = {f".claude/skills/m/{f}.md": f"{v}\n" for v, f, _ in rows if v}
        return files, self.claude([(s, v) for v, _, s in rows])

    def base_files(self):
        files, claude = self.side(0)
        manifest = MANIFEST | {"claude_md_sections": self.names("sect")}
        return super().base_files() | files | {"setup/manifest.json": json.dumps(manifest), "CLAUDE.md": claude}

    def test_every_state(self):
        self.assertEqual(self.setup("install").returncode, 0)
        projects = [case[2] for case in self.CASES]
        for (_, _, v), f in zip(self.CASES, self.names("file")):
            path = self.target / f".claude/skills/m/{f}.md"
            if v:
                self.write(self.target, f".claude/skills/m/{f}.md", f"{v}\n")
            elif path.exists():
                path.unlink()
        self.write(self.target, "CLAUDE.md", self.claude(zip(self.names("sect"), projects)))

        files, claude = self.side(1)
        gone = [f".claude/skills/m/{f}.md" for (b, n, _), f in zip(self.CASES, self.names("file")) if b and not n]
        self.land(3, "Every state", files | {"CLAUDE.md": claude}, delete=gone)
        r = self.setup("update")
        self.assertIn(r.returncode, (0, 1), r.stderr)
        needs = r.stdout.partition("needs you:\n")[2]
        sections = dict(re.findall(r"^## (sect\d+)\n(.*)$", self.read("CLAUDE.md"), re.MULTILINE))
        for (b, n, p), f, s in zip(self.CASES, self.names("file"), self.names("sect")):
            path = self.target / f".claude/skills/m/{f}.md"
            found = {f"{f}.md": path.read_text().rstrip("\n") if path.exists() else None, f"'{s}'": sections.get(s)}
            for token, have in found.items():
                with self.subTest(item=token, base=b, new=n, project=p):
                    if p == n:
                        self.assertEqual(have, p)
                        self.assertNotIn(token, r.stdout)
                    elif p == b:
                        self.assertEqual(have, n)
                        self.assertNotIn(token, needs)
                    elif p is None:  # the project deleted it, the workflow changed it: stays deleted, said so
                        self.assertIsNone(have)
                        self.assertNotIn(token, needs)
                        self.assertRegex(r.stdout, rf"kept deleted .*{re.escape(token)}")
                    else:
                        self.assertTrue(have == p or token in needs, f"{token} is {have!r} with no needs-you line")


if __name__ == "__main__":
    unittest.main()
