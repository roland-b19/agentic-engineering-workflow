"""Tests for the workflow installer (setup/setup.py) and the manifest it reads (setup/manifest.json)."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "setup/setup.py"
sys.path.insert(0, str(ROOT / ".claude/skills/review-change/scripts"))
sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folder
from risk_tier import glob_pattern  # noqa: E402
from test_overlap import RepoCase  # noqa: E402  (its git and write helpers)
from test_synced_copies import PLACEHOLDER as PLACEHOLDER_STOP  # noqa: E402

MANIFEST = {
    "ship": [".claude/skills/**"],
    "claude_md_sections": ["Golden rules"],
    "gitignore": ["!.claude/", ".claude/worktrees/"],
    "templates": [".claude/skills/kb/assets/*.md"],
    "repo_only": ["CLAUDE.md", "docs/**", "setup/**"],
}
CLAUDE = "# Workflow\n\n## Golden rules\n1. One.\n2. Two.\n\n## Knowledge base\nKB.\n"
RULES = "".join(f"line {i}\n" for i in range(1, 10))


def hooks(event, command, matcher=None, timeout=10):
    group = {"hooks": [{"type": "command", "command": command, "timeout": timeout}]}
    if matcher:
        group = {"matcher": matcher} | group
    return {"hooks": {event: [group]}}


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


class SetupCase(RepoCase):
    """A workflow repo (src) with one commit, and an empty project (target) with one commit; RepoCase's
    origin and main folder are not made."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(os.path.realpath(tmp.name))
        self.src, self.target = self.root / "src", self.root / "target"
        for repo in (self.src, self.target):
            self.git(self.root, "init", "-q", "-b", "main", str(repo))
            self.git(repo, "config", "user.email", "test@example.com")
            self.git(repo, "config", "user.name", "Test")
        self.git(self.src, "remote", "add", "origin", "https://github.com/someone/workflow.git")
        self.write(self.target, "README.md", "project\n")
        self.commit(self.target, "init")
        self.base = self.make_source(self.base_files())

    def base_files(self):
        return {
            "setup/manifest.json": json.dumps(MANIFEST, indent=2),
            "CLAUDE.md": CLAUDE,
            ".claude/skills/a/SKILL.md": "a\n",
            ".claude/skills/a/rules.md": RULES,
            ".claude/skills/a/old.md": "old\n",
            ".claude/skills/a/assets/hook-settings.json": json.dumps(hooks("PreToolUse", "python3 a_hook.py", "Bash")),
            ".claude/skills/v/assets/hook-settings.json": json.dumps(hooks("Stop", PLACEHOLDER_STOP)),
            ".claude/skills/kb/assets/status.md": "status template\n",
            "docs/kb/decisions/foundation.md": "# Foundation\n\n## D-001: First\n\n## D-002: Second\n",
            "docs/kb/archive/decisions.md": "# Archive\n",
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

    def settings(self):
        return json.loads(self.read(".claude/settings.json"))

    def commands(self):
        return {h["command"]: h for groups in self.settings()["hooks"].values() for g in groups for h in g["hooks"]}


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

    def test_the_hook_with_a_placeholder_is_not_added(self):
        self.setup("install")
        self.assertEqual(set(self.commands()), {"python3 a_hook.py"})
        self.assertEqual(self.settings()["hooks"]["PreToolUse"][0]["matcher"], "Bash")

    def test_a_second_run_changes_nothing(self):
        self.setup("install")
        before = self.snapshot()
        r = self.setup("install")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertNotIn("copied", r.stdout)
        self.assertNotIn("added", r.stdout)

    def test_the_section_goes_after_the_title(self):
        self.write(self.target, "CLAUDE.md", "# Project\n\nIntro.\n")
        self.setup("install")
        self.assertEqual(self.read("CLAUDE.md"), "# Project\n\n## Golden rules\n1. One.\n2. Two.\n\nIntro.\n")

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

    def test_existing_settings_keep_their_hooks(self):
        own = hooks("PostToolUse", "./lint.sh", "Edit") | {"model": "opus"}
        own["hooks"]["PreToolUse"] = [{"matcher": "Bash", "hooks": [{"type": "command", "command": "./mine.sh"}]}]
        self.write(self.target, ".claude/settings.json", json.dumps(own))
        self.assertEqual(self.setup("install").returncode, 0)
        settings = self.settings()
        self.assertEqual(settings["model"], "opus")
        self.assertEqual(set(self.commands()), {"./lint.sh", "./mine.sh", "python3 a_hook.py"})
        self.assertEqual(len(settings["hooks"]["PreToolUse"]), 1)  # joined the group with the same matcher

    def test_a_same_hook_with_other_fields_is_listed(self):
        self.write(self.target, ".claude/settings.json", json.dumps(hooks("PreToolUse", "python3 a_hook.py", "Bash", 99)))
        r = self.setup("install")
        self.assertEqual(r.returncode, 1)
        self.assertIn("hook PreToolUse [Bash]: python3 a_hook.py differs", r.stdout)
        self.assertEqual(self.commands()["python3 a_hook.py"]["timeout"], 99)

    def test_gitignore_lines_are_not_doubled(self):
        self.write(self.target, ".gitignore", "node_modules\n!.claude/")
        self.setup("install")
        self.assertEqual(self.read(".gitignore"), "node_modules\n!.claude/\n.claude/worktrees/\n")

    def test_the_clones_working_folder_is_ignored(self):
        self.write(self.src, ".claude/skills/a/SKILL.md", "uncommitted change\n")
        self.write(self.src, ".claude/skills/a/extra.md", "untracked\n")
        self.setup("install")
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "a\n")
        self.assertFalse((self.target / ".claude/skills/a/extra.md").exists())

    def test_a_source_commit_without_a_manifest(self):
        self.git(self.src, "rm", "-q", "setup/manifest.json")
        self.commit(self.src, "no manifest")
        r = self.setup("install")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "a\n")  # the running script's manifest ships it
        self.assertIn("## Golden rules", self.read("CLAUDE.md"))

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
                                            "## D-003: Third\n\n<!--\n## D-004: Commented out\n-->\n",
                                            "docs/kb/archive/decisions.md": "# Archive\n\n## D-002: Second\n"})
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
        self.assertIn("decisions superseded or archived:\n  D-002: Second\n", r.stdout)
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

    def test_a_project_deleted_file_stays_deleted_with_exit_0(self):
        (self.target / ".claude/skills/a/SKILL.md").unlink()
        self.land(3, "Change a", {".claude/skills/a/SKILL.md": "a2\n"})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("kept deleted .claude/skills/a/SKILL.md", r.stdout)
        self.assertFalse((self.target / ".claude/skills/a/SKILL.md").exists())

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

    def test_a_section_removed_upstream_and_here(self):
        self.write(self.target, "CLAUDE.md", "# Project\n")
        self.land(3, "Drop the golden rules", {"CLAUDE.md": "# Workflow\n\n## Knowledge base\nKB.\n"})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("kept deleted", r.stdout)
        self.assertEqual(self.read("CLAUDE.md"), "# Project\n")

    def test_golden_rules_section_merge(self):
        self.write(self.target, "CLAUDE.md", "# Project\n\n## Golden rules\n1. One.\n2. Two.\n3. Project's.\n\n## Mine\nx\n")
        self.land(3, "Reword rule one", {"CLAUDE.md": CLAUDE.replace("One.", "One, reworded.")})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read("CLAUDE.md"),
                         "# Project\n\n## Golden rules\n1. One, reworded.\n2. Two.\n3. Project's.\n\n## Mine\nx\n")

    def test_hooks_added_and_removed_and_templates_listed(self):
        self.land(3, "Hooks", {
            ".claude/skills/a/assets/hook-settings.json": json.dumps(hooks("PreToolUse", "python3 b_hook.py", "Bash")),
            ".claude/skills/v/assets/hook-settings.json": json.dumps(hooks("Stop", PLACEHOLDER_STOP, timeout=60)),
            ".claude/skills/kb/assets/status.md": "status template, changed\n"})
        r = self.setup("update")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(set(self.commands()), {"python3 b_hook.py"})
        self.assertIn("- .claude/settings.json: .claude/skills/v/assets/hook-settings.json changed and has a "
                      "placeholder", r.stdout)
        self.assertIn(f"  .claude/skills/kb/assets/status.md: git -C {self.src} diff {self.base[:7]} ", r.stdout)

    def test_a_hook_removed_upstream_but_changed_here_is_kept(self):
        settings = self.settings()
        settings["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"] = 15
        self.write(self.target, ".claude/settings.json", json.dumps(settings))
        self.land(3, "Drop the hook", {".claude/skills/a/assets/hook-settings.json": json.dumps({"hooks": {}})})
        r = self.setup("update")
        self.assertEqual(r.returncode, 1)
        self.assertIn("hook PreToolUse [Bash]: python3 a_hook.py was removed from the workflow, but the project "
                      "changed it", r.stdout)
        self.assertEqual(self.commands()["python3 a_hook.py"]["timeout"], 15)

    def test_a_hook_timeout_changed_upstream(self):
        self.land(3, "Timeout", {".claude/skills/a/assets/hook-settings.json":
                                 json.dumps(hooks("PreToolUse", "python3 a_hook.py", "Bash", 20))})
        self.assertEqual(self.setup("update").returncode, 0)
        self.assertEqual(self.commands()["python3 a_hook.py"]["timeout"], 20)

    def test_a_hook_timeout_changed_upstream_and_here(self):
        settings = self.settings()
        settings["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"] = 15
        self.write(self.target, ".claude/settings.json", json.dumps(settings))
        self.land(3, "Timeout", {".claude/skills/a/assets/hook-settings.json":
                                 json.dumps(hooks("PreToolUse", "python3 a_hook.py", "Bash", 20))})
        r = self.setup("update")
        self.assertEqual(r.returncode, 1)
        self.assertIn("changed in the workflow and in the project", r.stdout)
        self.assertEqual(self.commands()["python3 a_hook.py"]["timeout"], 15)


class StateTableTest(SetupCase):
    """Every state an item can be in, for files, CLAUDE.md sections and hooks, in one update: the
    workflow adds, removes or changes it (base, new), and the project has none, the base's, the new
    one or its own. The rule for each: the project's change is never lost without a needs-you line,
    a project that had the base gets the new one, and a project that already has the new one gets
    no line at all."""

    CASES = [(b, n, p) for b, n in ((None, "A"), ("A", None), ("A", "B")) for p in (None, "A", "B", "C")]
    TIMEOUT = {"A": 10, "B": 20, "C": 30}

    def names(self, kind):
        return [f"{kind}{i:02d}" for i in range(len(self.CASES))]

    def claude(self, values):
        return "# Workflow\n\n" + "".join(f"## {name}\n{v}\n\n" for name, v in values if v)

    def asset(self, values):
        return json.dumps({"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": name, "timeout": self.TIMEOUT[v]} for name, v in values if v]}]}})

    def side(self, i):
        """(files, CLAUDE.md, hook asset) of the workflow at the base (i=0) or the new commit (i=1)."""
        rows = [(case[i], f, s, h) for case, f, s, h in
                zip(self.CASES, self.names("file"), self.names("sect"), self.names("hook"))]
        files = {f".claude/skills/m/{f}.md": f"{v}\n" for v, f, _, _ in rows if v}
        return (files, self.claude([(s, v) for v, _, s, _ in rows]),
                self.asset([(h, v) for v, _, _, h in rows]))

    def base_files(self):
        files, claude, asset = self.side(0)
        manifest = MANIFEST | {"claude_md_sections": self.names("sect")}
        return super().base_files() | files | {"setup/manifest.json": json.dumps(manifest), "CLAUDE.md": claude,
                                               ".claude/skills/m/assets/hook-settings.json": asset}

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
        settings = self.settings()
        settings["hooks"]["Stop"] = json.loads(self.asset(zip(self.names("hook"), projects)))["hooks"]["Stop"]
        self.write(self.target, ".claude/settings.json", json.dumps(settings))

        files, claude, asset = self.side(1)
        gone = [f".claude/skills/m/{f}.md" for (b, n, _), f in zip(self.CASES, self.names("file")) if b and not n]
        self.land(3, "Every state", files | {"CLAUDE.md": claude, ".claude/skills/m/assets/hook-settings.json": asset},
                  delete=gone)
        r = self.setup("update")
        self.assertIn(r.returncode, (0, 1), r.stderr)
        needs = r.stdout.partition("needs you:\n")[2]
        timeouts = {c: h.get("timeout") for c, h in self.commands().items()}
        sections = dict(re.findall(r"^## (sect\d+)\n(.*)$", self.read("CLAUDE.md"), re.MULTILINE))
        values = {t: v for v, t in self.TIMEOUT.items()}
        for (b, n, p), f, s, h in zip(self.CASES, self.names("file"), self.names("sect"), self.names("hook")):
            path = self.target / f".claude/skills/m/{f}.md"
            found = {f"{f}.md": path.read_text().rstrip("\n") if path.exists() else None,
                     f"'{s}'": sections.get(s), f"Stop: {h}": values.get(timeouts.get(h))}
            for token, have in found.items():
                with self.subTest(item=token, base=b, new=n, project=p):
                    if p == n:
                        self.assertEqual(have, p)
                        self.assertNotIn(token, r.stdout)
                    elif p == b:
                        self.assertEqual(have, n)
                        self.assertNotIn(token, needs)
                    else:
                        self.assertTrue(have == p or token in needs, f"{token} is {have!r} with no needs-you line")


class OldBaseTest(SetupCase):
    """A base from before the installer and the decisions split: one decisions page, no manifest."""

    def base_files(self):
        files = super().base_files()
        del files["setup/manifest.json"], files["docs/kb/decisions/foundation.md"], files["docs/kb/archive/decisions.md"]
        return files | {"docs/kb/decisions.md": "# Decisions\n\n## D-001: First\n\n## D-002: Second\n"}

    def test_update_from_an_old_base(self):
        r = self.setup("install")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.git(self.src, "rm", "-q", "docs/kb/decisions.md")
        self.land(4, "Split decisions, add the manifest", {
            "setup/manifest.json": json.dumps(MANIFEST),
            "docs/kb/decisions/foundation.md": "# Foundation\n\n## D-001: First\n\n## D-003: Third\n",
            "docs/kb/archive/decisions.md": "# Archive\n\n## D-002: Second\n",
            ".claude/skills/a/SKILL.md": "a2\n"})
        r = self.setup("update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("decisions added:\n  D-003: Third\n", r.stdout)
        self.assertIn("decisions superseded or archived:\n  D-002: Second\n", r.stdout)
        self.assertEqual(self.read(".claude/skills/a/SKILL.md"), "a2\n")


if __name__ == "__main__":
    unittest.main()
