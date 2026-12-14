# Portable agentic engineering workflow

Rules, skills and a knowledge base that take Claude Code from a request to a merged pull request, in any coding project. I keep the design decisions and approve every merge; the agent does the planning, building, checking and hand-off by these rules.

## How a change flows
1. **Plan.** A new feature is planned with me first, on one checklisted page, and built only after I approve it (`plan-feature`, with an optional review by the `review-plan` subagent).
2. **Build and verify.** The agent writes the tests the change needs and runs the project's checks (`verify`).
3. **Deliver.** The change goes through a pull request with green CI and is merged only on my word (`merge-branch`).
4. **Remember.** Facts and decisions are written to a knowledge base in the repo, so a new session can continue without chat history (`maintain-kb`).

## What is inside
| Path | Holds |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | the golden rules, and which model and effort each kind of task gets |
| [`.claude/skills/`](.claude/skills) | the four skills above |
| [`.claude/agents/`](.claude/agents) | the plan-review subagent |
| [`setup/`](setup/README.md) | the installer: adds the workflow to a project and updates it later with a three-way merge |
| [`docs/kb/`](docs/kb/INDEX.md) | this repo's own knowledge base, including the reasons behind each decision |
| [`tests/`](tests) | tests for the workflow's own scripts |

## Checks
Python's standard library is all they need:

```sh
python3 scripts/check.py
```

It runs the 80 tests and the knowledge-base check.

## Install it in a project
See [setup/README.md](setup/README.md). I use it in my [Life Tracker](https://github.com/roland-b19/life-tracker).
