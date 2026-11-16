---
name: maintain-kb
description: Builds and maintains the project's markdown knowledge base in docs/kb, its "second brain" of product and domain knowledge, decisions, architecture, conventions, status and session history. Use when the user says "update the knowledge base", "update the kb with what we worked on", "build/create the knowledge base", or "check/lint/clean up the kb", and right after a change alters a fact, decision, rule or convention, to record it then and there.
---

# Maintain the knowledge base

The knowledge base (KB) lives in `docs/kb/`. It holds what an engineer on the project keeps in their head and the code doesn't show: the product and its domain, decisions and their reasons, how things fit together, and where work stands. `CLAUDE.md` imports `docs/kb/INDEX.md`, so the index loads in every session. Every other page is read only when a task needs it.

Pick the operation:
- No `docs/kb/` yet, or "build the knowledge base" → read `references/init.md`.
- "Update the knowledge base…", or a change just altered a fact, decision, rule or convention (golden rule 5) → follow **Update** below.
- "Check / lint / clean up the KB", or the check script flags a past month that needs a rollup → read `references/lint.md`.

## Rules (for every operation)

1. **Store the why, not the what.** Record decisions, rejected alternatives, intent, gotchas, current state and open threads. Don't copy what code or git already shows (file lists, signatures, diffs): it costs tokens and goes stale.
2. **One home per fact.** Each fact lives on exactly one page, and other pages link to it. This prevents contradictions. The KB is the only home for project facts. Personal notes go in `CLAUDE.local.md` or `~/.claude/CLAUDE.md`, and secrets go nowhere in either.
3. **State pages describe the present.** Rewrite the affected section of architecture, status and conventions pages so it matches reality. History goes only in `log/` and `decisions.md`.
4. **Never delete knowledge.** A superseded decision gets `Status: superseded by D-NNN (date)` and moves to `archive/decisions.md`. Content removed from a page moves to `archive/<page>.md` under a dated heading.
5. **Code wins.** If the KB contradicts the code, the KB is wrong. Fix it whenever you notice, not only during updates.
6. **Stay small.** Keep `INDEX.md` to 60 lines or fewer and each page to 250 lines or fewer. Split a page that grows past the cap by subtopic and index the parts. When INDEX passes 55 lines, group its entries under section index pages, so it stays under its cap.
7. **Edit, don't rewrite.** Change only the affected lines with Edit. Never regenerate a whole page to change one section.

## Layout and page format

```
docs/kb/
  INDEX.md          project summary, current state (2–4 lines), page map with one-line summaries
  domain.md         the product and its domain: users, features and specs, domain rules, glossary, config values and why
  architecture.md   how the system fits together and why
  decisions.md      active decisions: D-001, D-002, …
  conventions.md    patterns, gotchas, how we work
  status.md         in progress, next steps, open questions
  log/YYYY-MM.md    one short entry per session
  archive/          superseded decisions and removed content (create when first needed)
```

Every page except INDEX, `log/` and `archive/` starts with this frontmatter:

```
---
summary: One line saying what this page answers.
covers: src/auth/**, src/session.ts
last_verified: YYYY-MM-DD
---
```

`covers` is optional: the repo-relative globs of the code the page describes. The check script uses it to flag pages whose code changed after they were last verified. Templates are in `assets/`. A page with no template of its own starts from `assets/page.md`. Give pages clear names (`payments-flow.md`, not `notes2.md`).

## Update

1. **Collect.** From this conversation, list everything durable that happened: decisions and the alternatives rejected, product and domain facts the user explained (features, specs, business rules, terms, config values and their reasons), changes to how the system works, new conventions or gotchas, user preferences, finished work and open threads. In a git repo, also run `git status --short` and `git diff --stat` to catch changes the conversation doesn't mention. Drop anything transient, such as chat, or debugging dead ends that don't teach a gotcha.
2. **Route** each item to its one home:
   - product, spec, domain rule, term, or a config value and its reason → `domain.md`
   - decision → a new `D-NNN` entry in `decisions.md` (if it replaces an older decision, apply rule 4)
   - how the system works → the relevant section of `architecture.md` or a topic page
   - the project's one way to do a job, a deprecated pattern, a gotcha or a preference → `conventions.md`
   - remaining usages of a deprecated pattern → `status.md`
   - progress, next steps, open questions → `status.md` (rewritten to the current picture)
   - a topic with no page it fits, or one that would push its page past 250 lines → a new page from `assets/page.md`, plus an INDEX entry
3. **Apply** with targeted edits. Set `last_verified` to today on each page you changed or checked against the code.
4. **Log.** Append a session entry to `log/YYYY-MM.md`, creating it from `assets/log-month.md` for a new month. Include the date, a title, 3–6 bullets of what was done or decided (link the `D-NNN` entries) and what's next.
5. **Index.** Update INDEX.md: the current-state lines, plus the page map if pages were added, renamed or split.
6. **Check.** Run the check script from this skill's base directory:
   `python3 <this skill's base directory>/scripts/kb_check.py docs/kb`
   Fix every ERROR. For each WARN:
   - If a page's covered code changed and was touched this session, re-verify the page.
   - If a past month needs a rollup, do it as described in `references/lint.md`.
   - Otherwise, list the warning in your report.
7. **Report** in 3–5 lines: pages changed, decisions recorded and warnings left open. Don't paste KB content into the chat.
