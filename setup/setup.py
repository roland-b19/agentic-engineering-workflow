#!/usr/bin/env python3
"""Install the workflow into a project, or bring an installed project up to date.

Usage:
  python3 -I <clone>/setup/setup.py install <clone> <target>
  python3 -I <clone>/setup/setup.py update <clone> <target>

<clone> is a clone of the workflow repo; <target> is the project's top folder, a git repo.
Everything it installs comes from the clone's commits through git, never its working folder, so local
files (such as __pycache__) stay out; only its helper modules (risk_tier, kb_check) load from the
folder. What ships is in setup/manifest.json at that commit.

install copies the shipped files, the CLAUDE.md sections, the hook entries without a `<...>`
placeholder and the .gitignore lines, and records the clone's repo and commit in
<target>/.claude/workflow.json. It never overwrites a project file that differs.
update merges the changes between the recorded commit (base) and the clone's HEAD (new) three ways,
keeping the project's own changes, and prints a changelog: the PR titles of the merges that changed
shipped files or CLAUDE.md sections, and the decisions added and archived.

Prints one line per action, then a `needs you:` list of what the agent must settle with the user.
Exit code 0 when that list is empty, 1 when it is not, 2 on an error.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills"
sys.path[:0] = [str(SKILLS / "review-change/scripts"), str(SKILLS / "maintain-kb/scripts")]
sys.dont_write_bytecode = True  # leave nothing behind in the clone
from risk_tier import glob_pattern  # noqa: E402  (one glob syntax for the tier lists and the manifest)
from kb_check import COMMENT, is_decision_file  # noqa: E402  (read decision pages as kb_check does)

MANIFEST = "setup/manifest.json"
RECORD = ".claude/workflow.json"
SETTINGS = ".claude/settings.json"
HOOK_ASSET = re.compile(r"\.claude/skills/[^/]+/assets/hook-settings\.json\Z")
PLACEHOLDER = re.compile(r"<[^<>\n]+>")  # a part of an asset's command each project fills in
DECISION = re.compile(r"^## (D-\d+):[ \t]*(.*)$", re.MULTILINE)  # kb_check's, plus the title
ARCHIVED_DECISIONS = "archive/decisions.md"


class SetupError(Exception):
    pass


def git(repo, *args, binary=False, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=not binary)
    if check and r.returncode != 0:
        err = r.stderr if isinstance(r.stderr, str) else r.stderr.decode(errors="replace")
        raise SetupError(f"git {' '.join(args)}: {err.strip()}")
    return r


class Source:
    """One commit of the workflow repo, read through git."""

    def __init__(self, clone, commit):
        self.clone, self.commit = clone, commit
        self.files = {}  # path -> (mode, blob sha)
        out = git(clone, "ls-tree", "-r", "-z", "--full-tree", commit).stdout
        for item in filter(None, out.split("\0")):
            meta, path = item.split("\t", 1)
            mode, kind, sha = meta.split()
            if kind == "blob":
                self.files[path] = (mode, sha)
        own = self.read(MANIFEST)
        if own is None:
            raise SetupError(f"commit {commit[:7]} has no {MANIFEST}: it is from before the installer")
        self.manifest = json.loads(own)
        globs = [glob_pattern(g) for g in self.manifest["ship"]]
        self.ships = {p for p in self.files if any(g.match(p) for g in globs)}  # the paths it ships

    def read(self, path):
        """The file's bytes at this commit, or None."""
        if path not in self.files:
            return None
        return git(self.clone, "cat-file", "blob", self.files[path][1], binary=True).stdout

    def text(self, path):
        data = self.read(path)
        return None if data is None else data.decode()

    def executable(self, path):
        return self.files.get(path, ("",))[0] == "100755"

    def sha(self, path):
        return self.files.get(path, ("", None))[1]


class Run:
    """The target project, and what this run did and left for the agent."""

    def __init__(self, target):
        self.target = target
        self.needs = []

    def did(self, line):
        print(line)

    def need(self, line):
        self.needs.append(line)

    def path(self, rel):
        """The path in the target. A symbolic link may not lead outside it: a project's link must not
        make the installer write to another place on the machine."""
        p = self.target / rel
        try:
            inside = p.resolve().is_relative_to(self.target)
        except RuntimeError as e:  # a link loop, before Python 3.13 (later ones raise OSError)
            raise SetupError(f"{rel}: {e}")
        if not inside:
            raise SetupError(f"{rel} leads outside {self.target} through a symbolic link; remove the link")
        return p

    def read(self, rel):
        p = self.path(rel)
        return p.read_bytes() if p.is_file() else None

    def write(self, rel, data, executable=False):
        p = self.path(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
        if executable:
            self.set_executable(rel, True)

    def executable(self, rel):
        return bool(self.path(rel).stat().st_mode & 0o100)

    def set_executable(self, rel, flag):
        p = self.path(rel)
        mode = p.stat().st_mode
        p.chmod(mode | 0o111 if flag else mode & ~0o111)

    def match_mode(self, rel, flag):
        """Give the project's file the workflow's executable bit, saying so when it changes."""
        if self.executable(rel) != flag:
            self.set_executable(rel, flag)
            self.did(f"made {rel} {'executable' if flag else 'not executable'}")

    def delete(self, rel):
        p = self.path(rel)
        p.unlink()
        parent = p.parent
        while parent != self.target and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent

    def finish(self):
        if self.needs:
            print("needs you:")
            for line in self.needs:
                print(f"- {line}")
            return 1
        return 0


# ---- CLAUDE.md sections ----

def next_section(lines, start=0):
    """Index of the first `##` heading line at or after start, or len(lines)."""
    return next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))


def section_span(lines, heading):
    """(start, end) line indexes of the `## heading` section, without its trailing blank lines, or None."""
    start = next((i for i, line in enumerate(lines) if line.rstrip() == f"## {heading}"), None)
    if start is None:
        return None
    end = next_section(lines, start + 1)
    while end > start + 1 and not lines[end - 1].strip():
        end -= 1
    return start, end


def get_section(text, heading):
    if text is None:
        return None
    lines = text.split("\n")
    span = section_span(lines, heading)
    return None if span is None else "\n".join(lines[span[0]:span[1]]) + "\n"


def put_section(text, heading, block, after=None):
    """The text with the section replaced by block, or removed when block is None. A missing section
    goes right after the `## after` section when the text has one, so shipped sections keep the
    manifest's order; otherwise before the first `##` section (at the end if there is none), so no
    text of the project's, such as the intro under the title, ends up inside it."""
    lines = (text or "").split("\n")
    span = section_span(lines, heading)
    new = [] if block is None else block.rstrip("\n").split("\n")
    if span:
        start, end = span
        if block is None:  # also drop the blank lines that separated it
            while end < len(lines) and not lines[end].strip():
                end += 1
        return "\n".join(lines[:start] + new + lines[end:])
    prev = section_span(lines, after) if after else None
    first = prev[1] if prev else next_section(lines)
    head, tail = lines[:first], lines[first:]
    while tail and not tail[0].strip():
        tail.pop(0)
    while head and not head[-1].strip():
        head.pop()
    return "\n".join(head + ([""] if head else []) + new + [""] + tail)


# ---- hooks ----

def hook_entries(settings):
    """{(event, matcher, command): hook} for every hook in a settings object."""
    out = {}
    for event, groups in (settings or {}).get("hooks", {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                out[(event, group.get("matcher"), hook.get("command"))] = hook
    return out


def add_hook(settings, key, hook):
    event, matcher, _ = key
    groups = settings.setdefault("hooks", {}).setdefault(event, [])
    for group in groups:
        if group.get("matcher") == matcher:
            group.setdefault("hooks", []).append(hook)
            return
    groups.append(({"matcher": matcher} if matcher is not None else {}) | {"hooks": [hook]})


def set_hook(settings, key, hook):
    """Replace (hook given) or remove (None) the hook with this key."""
    event, matcher, command = key
    groups = settings["hooks"][event]
    for group in groups:
        if group.get("matcher") == matcher:
            hooks = group["hooks"]
            for i, h in enumerate(hooks):
                if h.get("command") == command:
                    if hook is None:
                        del hooks[i]
                    else:
                        hooks[i] = hook
                    break
    settings["hooks"][event] = [g for g in groups if g.get("hooks")]
    if not settings["hooks"][event]:
        del settings["hooks"][event]


def describe(key):
    event, matcher, command = key
    return f"{event}{f' [{matcher}]' if matcher else ''}: {command}"


class Settings:
    def __init__(self, run):
        self.run = run
        data = run.read(SETTINGS)
        try:
            self.data = json.loads(data) if data is not None else {}
        except json.JSONDecodeError as e:
            raise SetupError(f"{SETTINGS} is not valid JSON: {e}")
        self.loaded = json.dumps(self.data)

    def save(self):
        if json.dumps(self.data) != self.loaded:
            self.run.write(SETTINGS, json.dumps(self.data, indent=2) + "\n")


# ---- shared steps ----

def append_gitignore(run, lines):
    current = (run.read(".gitignore") or b"").decode()
    have = {line.strip() for line in current.split("\n")}
    missing = [line for line in lines if line not in have]
    if missing:
        if current and not current.endswith("\n"):
            current += "\n"
        run.write(".gitignore", current + "".join(f"{line}\n" for line in missing))
        run.did(f"added to .gitignore: {', '.join(missing)}")


def origin_url(clone):
    r = git(clone, "remote", "get-url", "origin", check=False)
    return r.stdout.strip() if r.returncode == 0 else None


def write_record(run, clone, commit, keep=None):
    today = datetime.date.today().isoformat()
    record = {"source": origin_url(clone), "commit": commit,
              "installed": (keep or {}).get("installed", today), "updated": today}
    if keep and all(keep.get(k) == record[k] for k in ("source", "commit")):
        return
    run.write(RECORD, json.dumps(record, indent=2) + "\n")
    run.did(f"recorded {RECORD}: commit {commit[:7]}")


def check_repos(clone, target):
    if git(target, "rev-parse", "--git-dir", check=False).returncode != 0:
        raise SetupError(f"{target} is not a git repo")
    r = git(clone, "rev-parse", "--verify", "-q", "HEAD^{commit}", check=False)
    if r.returncode != 0:
        raise SetupError(f"{clone} has no commits")
    return r.stdout.strip()


# ---- install ----

def install(clone, target):
    run = Run(target)
    new = Source(clone, check_repos(clone, target))
    for path in sorted(new.ships):
        data, have = new.read(path), run.read(path)
        if have is None:
            run.write(path, data, new.executable(path))
            run.did(f"copied {path}")
        elif have != data:
            run.need(f"{path}: the project has a different file; compare it with the clone's copy")
        else:
            run.match_mode(path, new.executable(path))

    claude_md = original = (run.read("CLAUDE.md") or b"").decode() or None
    source_md = new.text("CLAUDE.md")
    heads = new.manifest["claude_md_sections"]
    for i, heading in enumerate(heads):
        block = get_section(source_md, heading)
        have = get_section(claude_md, heading)
        if block is None:
            continue
        if have is None:
            claude_md = put_section(claude_md, heading, block, after=heads[i - 1] if i else None)
            run.did(f"added the '{heading}' section to CLAUDE.md")
        elif have.rstrip() != block.rstrip():
            run.need(f"CLAUDE.md: the project's '{heading}' section differs from the workflow's")
    if claude_md != original:
        run.write("CLAUDE.md", claude_md)

    settings = Settings(run)
    for path in sorted(p for p in new.ships if HOOK_ASSET.match(p)):
        text = new.text(path)
        if PLACEHOLDER.search(text):
            run.did(f"skipped {path}: it has a placeholder, its skill's setup step adds it")
            continue
        have = hook_entries(settings.data)
        for key, hook in hook_entries(json.loads(text)).items():
            if key not in have:
                add_hook(settings.data, key, hook)
                run.did(f"added hook {describe(key)}")
            elif have[key] != hook:
                run.need(f"{SETTINGS}: hook {describe(key)} differs from {path}: {json.dumps(have[key])} "
                         f"here, {json.dumps(hook)} in the workflow")
    settings.save()

    append_gitignore(run, new.manifest["gitignore"])
    record = run.read(RECORD)
    write_record(run, clone, new.commit, json.loads(record) if record else None)
    return run.finish()


# ---- update ----

def merge_text(base, ours, theirs, labels):
    """(merged bytes, conflict count) from git merge-file."""
    with tempfile.TemporaryDirectory() as tmp:
        names = []
        for name, data in (("ours", ours), ("base", base), ("theirs", theirs)):
            p = Path(tmp) / name
            p.write_bytes(data)
            names.append(str(p))
        r = subprocess.run(["git", "merge-file", "-p", "--diff3", "-L", labels[0], "-L", labels[1],
                            "-L", labels[2], *names], capture_output=True)
    if r.returncode < 0 or r.returncode > 127:
        raise SetupError(f"git merge-file failed: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout, r.returncode


def three_way(run, what, base, new, have, labels):
    """Merge one item: the project's copy (have) with the workflow's change from base to new.
    Returns the bytes to write, or None to leave it as it is."""
    if base == new or have == new:
        return None
    if have == base:
        return new
    merged, conflicts = merge_text(base, have, new, labels)
    if conflicts:
        run.need(f"{what}: {conflicts} conflict(s) between the project's changes and the workflow's; "
                 "resolve the markers")
    return merged


def decisions(src):
    active, archived = {}, {}
    for path in src.files:
        rel = path.removeprefix("docs/kb/")
        if rel != path and is_decision_file(rel):
            found = DECISION.findall(COMMENT.sub("", src.text(path)))
            (archived if rel == ARCHIVED_DECISIONS else active).update(found)
    return active, archived


def sections_changed(clone, merge, headings):
    """Whether the merge changed one of the CLAUDE.md sections that ship."""
    texts = [git(clone, "show", f"{rev}:CLAUDE.md", check=False) for rev in (f"{merge}^1", merge)]
    old, now = (r.stdout if r.returncode == 0 else None for r in texts)
    return any(get_section(old, h) != get_section(now, h) for h in headings)


def changelog(clone, base, new, shipped):
    print(f"changelog {base.commit[:7]}..{new.commit[:7]}:")
    headings = set(base.manifest["claude_md_sections"]) | set(new.manifest["claude_md_sections"])
    out = git(clone, "log", "--first-parent", "--merges", "--reverse", "--format=%H%x00%s%x00%b%x1e",
              f"{base.commit}..{new.commit}").stdout
    for record in filter(None, (r.strip("\n") for r in out.split("\x1e"))):
        sha, subject, body = record.split("\0")
        touched = git(clone, "diff-tree", "-r", "--name-only", "--no-commit-id", f"{sha}^1", sha).stdout.split("\n")
        if not any(p in shipped for p in touched) and not (
                "CLAUDE.md" in touched and sections_changed(clone, sha, headings)):
            continue
        number = re.search(r"#(\d+)", subject)
        title = next((line.strip() for line in body.split("\n") if line.strip()), subject)
        print(f"  {f'PR #{number.group(1)}' if number else sha[:7]}: {title}")
    (base_active, base_archived), (new_active, new_archived) = decisions(base), decisions(new)
    added = [(d, h) for d, h in new_active.items() if d not in base_active and d not in base_archived]
    gone = [(d, h) for d, h in new_archived.items() if d not in base_archived]
    for label, items in (("decisions added", added), ("decisions superseded or archived", gone)):
        if items:
            print(f"{label}:")
            for d, h in sorted(items, key=lambda item: int(item[0][2:])):
                print(f"  {d}: {h}")


def update(clone, target):
    run = Run(target)
    head = check_repos(clone, target)
    raw = run.read(RECORD)
    if raw is None:
        raise SetupError(f"{RECORD} is missing: the workflow is not installed here (run install)")
    record = json.loads(raw)
    base_sha = git(clone, "rev-parse", "--verify", "-q", f"{record.get('commit')}^{{commit}}", check=False)
    if base_sha.returncode != 0:
        raise SetupError(f"the clone has no commit {record.get('commit')}: use a full clone of {record.get('source')}")
    if base_sha.stdout.strip() == head:
        print("up to date")
        return 0
    new = Source(clone, head)
    base = Source(clone, base_sha.stdout.strip())
    changelog(clone, base, new, base.ships | new.ships)
    labels = ("project", base.commit[:7], new.commit[:7])

    for path in sorted(base.ships | new.ships):
        if path in base.ships and path in new.ships and base.files[path] == new.files[path]:
            continue  # unchanged upstream: whatever the project has stays
        b = base.read(path) if path in base.ships else None
        n = new.read(path) if path in new.ships else None
        have = run.read(path)
        if b is not None and n is not None:
            if have is None:
                if b != n:
                    run.did(f"kept deleted {path} (the project deleted it; the workflow changed it)")
                continue
            result = three_way(run, path, b, n, have, labels)
            if result is not None:
                run.write(path, result, new.executable(path))
                run.did(f"updated {path}" if result == n else f"merged {path}")
            if base.executable(path) != new.executable(path):
                run.match_mode(path, new.executable(path))
        elif n is not None:
            if have is None:
                run.write(path, n, new.executable(path))
                run.did(f"added {path}")
            elif have != n:
                run.need(f"{path}: new in the workflow, but the project has a different file here")
            else:
                run.match_mode(path, new.executable(path))
        elif have is not None:
            if have == b:
                run.delete(path)
                run.did(f"deleted {path} (removed from the workflow)")
            else:
                run.need(f"{path}: removed from the workflow, but the project changed it; keep or delete it")

    claude_md = original = (run.read("CLAUDE.md") or b"").decode() or None
    base_md, new_md = base.text("CLAUDE.md"), new.text("CLAUDE.md")
    base_heads, new_heads = base.manifest["claude_md_sections"], new.manifest["claude_md_sections"]
    for heading in dict.fromkeys(base_heads + new_heads):  # a section that stops shipping is removed, as a file is
        b = get_section(base_md, heading) if heading in base_heads else None
        n = get_section(new_md, heading) if heading in new_heads else None
        have = get_section(claude_md, heading)
        what = f"CLAUDE.md '{heading}' section"
        if have is None:
            if b is None and n is not None:
                i = new_heads.index(heading)
                claude_md = put_section(claude_md, heading, n, after=new_heads[i - 1] if i else None)
                run.did(f"added the {what}")
            elif n is not None and b != n:
                run.did(f"kept deleted the {what} (the project deleted it; the workflow changed it)")
            continue
        if n is None:
            if b is not None and have.rstrip() == b.rstrip():
                claude_md = put_section(claude_md, heading, None)
                run.did(f"removed the {what} (removed from the workflow)")
            elif b is not None:
                run.need(f"{what}: removed from the workflow, but the project changed it; keep or delete it")
            continue
        if b is None:
            if have.rstrip() != n.rstrip():
                run.need(f"{what}: new in the workflow, but the project has a different section with this heading")
            continue
        if have.rstrip() == b.rstrip():
            have = b  # trailing blank lines are not a project change
        result = three_way(run, what, b.encode(), n.encode(), have.encode(), labels)
        if result is not None:
            claude_md = put_section(claude_md, heading, result.decode())
            run.did(f"updated the {what}" if result == n.encode() else f"merged the {what}")
    if claude_md != original:
        run.write("CLAUDE.md", claude_md)

    settings = Settings(run)
    for path in sorted(p for p in base.ships | new.ships if HOOK_ASSET.match(p)):
        b_text = base.text(path) if path in base.ships else None
        n_text = new.text(path) if path in new.ships else None
        if b_text == n_text:
            continue
        if PLACEHOLDER.search(b_text or "") or PLACEHOLDER.search(n_text or ""):
            run.need(f"{SETTINGS}: {path} changed and has a placeholder; apply the change by hand "
                     f"(git -C {clone} diff {base.commit[:7]} {new.commit[:7]} -- {path})")
            continue
        be = hook_entries(json.loads(b_text) if b_text else None)
        ne = hook_entries(json.loads(n_text) if n_text else None)
        for key in sorted(set(be) | set(ne), key=str):
            have = hook_entries(settings.data).get(key)
            if key not in ne:
                if have == be[key]:
                    set_hook(settings.data, key, None)
                    run.did(f"removed hook {describe(key)}")
                elif have is not None:
                    run.need(f"{SETTINGS}: hook {describe(key)} was removed from the workflow, but the project "
                             f"changed it to {json.dumps(have)}; keep or delete it")
            elif key not in be:
                if have is None:
                    add_hook(settings.data, key, ne[key])
                    run.did(f"added hook {describe(key)}")
                elif have != ne[key]:
                    run.need(f"{SETTINGS}: hook {describe(key)} is new in the workflow as {json.dumps(ne[key])}, "
                             f"but the project has {json.dumps(have)}")
            elif be[key] != ne[key] and have is not None and have != ne[key]:
                if have == be[key]:
                    set_hook(settings.data, key, ne[key])
                    run.did(f"updated hook {describe(key)}")
                else:
                    run.need(f"{SETTINGS}: hook {describe(key)} changed in the workflow and in the project: "
                             f"was {json.dumps(be[key])}, workflow {json.dumps(ne[key])}, project {json.dumps(have)}")
    settings.save()

    templates = [glob_pattern(g) for g in new.manifest["templates"]]
    changed = [p for p in sorted(base.ships | new.ships)
               if any(t.match(p) for t in templates) and base.sha(p) != new.sha(p)]
    if changed:
        print("templates changed (apply what fits to the project's files made from them):")
        for p in changed:
            print(f"  {p}: git -C {clone} diff {base.commit[:7]} {new.commit[:7]} -- {p}")

    append_gitignore(run, new.manifest["gitignore"])
    write_record(run, clone, new.commit, record)
    return run.finish()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Install or update the workflow in a project.")
    parser.add_argument("mode", choices=("install", "update"))
    parser.add_argument("clone", type=Path, help="a clone of the workflow repo")
    parser.add_argument("target", type=Path, help="the project's top folder")
    args = parser.parse_args(argv)
    clone, target = args.clone.resolve(), args.target.resolve()
    try:
        return (install if args.mode == "install" else update)(clone, target)
    except (SetupError, OSError, json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
