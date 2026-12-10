---
name: implement
description: "Implement one ticket, or a piece of work from the conversation, in an isolated worktree or branch: test-first, verified, committed, then reviewed. Use when the user gives a ticket reference or describes work to build."
disable-model-invocation: true
---

# Implement

Build one piece of work, test-first, in its own worktree or branch.

Adapted from mattpocock/skills (`implement`), MIT License.

Ticket mode only. Spec mode (a whole spec across its tickets and repos) and work tracking are added by later tickets, ISSUES-33 and ISSUES-34.

## Read first

- `docs/agents/layout.md`: topology, repos, `isolation`, `verify`. If missing, tell the user to run `/bedrock:setup` and stop.
- `docs/agents/domain.md`: the glossaries and ADRs of the area; use their vocabulary.
- `docs/agents/issue-tracker.md`: follow its operations by name (fetch, ticket reference, and so on).

## 1. Find the work

- A ticket reference: fetch it, and its spec when it has one, through the tracker's "fetch". State the ticket's title before doing anything else.
- No reference: the work is what the user described in the conversation; state it in one line.
- Ask when the reference is ambiguous, or when it could be a spec rather than a ticket (a spec is not built here).
- A ticket with `kind: human` is refused: say it needs a person (credentials, an infra apply, manual config, a decision), list its manual steps, and stop. Never give it to an agent.

## 2. Isolate

Read `isolation` in `layout.md`. The repo is the one the ticket's `repo` names in `layout.md` (the only repo for `single`).

- `worktree`: `git -C <repo> worktree add <repo>/.worktrees/<id> -b ticket/<id>`, and work only inside it.
- `branch`: refuse to start when `git -C <repo> status --porcelain` shows changes; otherwise `git -C <repo> switch -c ticket/<id>`.
- Both start from the repo's current HEAD (when called from spec mode, that is the integration branch). Say which base you used, e.g. "based on `integration/foo` at `a1b2c3d`".
- `<id>` is the ticket reference as a branch-safe slug; for plain conversation, a short slug of the work.
- Use the current branch, with no new branch or worktree, only when the user asks for it in words.

No `isolation` in `layout.md`: ask once (this is not a setup rerun, only this question):

1. worktree + don't ask again (recommended)
2. worktree, just this time
3. new branch + don't ask again
4. new branch, just this time

"Don't ask again" adds only the `isolation:` line to `layout.md`, as the first line of the front matter. Show that diff first and warn that the file is shared: it applies to everyone in this repo. Touch nothing else in `layout.md`. The "just this time" answers write nothing.

## 3. Verify command

Use the `verify` of the context the work is in (top-level for `single`). When it is missing, detect one as `/bedrock:setup` does (`package.json` scripts with the lockfile's package manager, `Makefile`, `build.gradle(.kts)`, `Cargo.toml`, `go.mod`, `pyproject.toml`), show what was found and why, and confirm it with the user once. Then suggest re-running `/bedrock:setup` to record it. Never write `verify` into `layout.md` here.

## 4. Build

Call the Skill tool with "tdd" where possible, at pre-agreed seams. Each acceptance criterion of the ticket becomes a check first.

Run typechecking regularly, single test files regularly, and the verify command once at the end.

## 5. Commit and review

1. Commit the work to the isolated branch. Follow the repo's commit conventions; no AI attribution.
2. Call the Skill tool with "code-review" on the work.
3. Commit the fixes on top as a separate commit.
4. Report the branch, the base, the commits, the verify result, and any acceptance criterion not met. Do not merge, and do not push unless asked.
