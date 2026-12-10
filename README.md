# bedrock

A sturdier setup layer for [Matt Pocock's engineering skills](https://github.com/mattpocock/skills). It does the same job with more underneath: more issue trackers, multi-repo workspaces, configurable glossary and ADR locations, specs whose user stories are separate files, and tickets with typed blocking edges.

Bedrock sits beside Pocock's plugin, it does not replace it. Skills it doesn't change (`tdd`, `grilling`, `domain-modeling`, `code-review`, `prototype`, `retro`, `research`, ...) are his, and bedrock points at them.

## Install

Inside Claude Code, install Pocock's plugin first, then bedrock:

```
/plugin marketplace add mattpocock/skills
/plugin install mattpocock-skills@mattpocock
/plugin marketplace add rcmendes/bedrock
/plugin install bedrock@bedrock
```

Run `/bedrock:setup` once per project. To try a local checkout instead:

```bash
claude --plugin-dir /path/to/bedrock
```

## Skills

| Skill | What it does |
|---|---|
| `/bedrock:setup` | Run once per project. Asks the topology (single, monorepo, multi-repo), the issue tracker, and where glossaries and ADRs live, then writes the config the skills read. |
| `/bedrock:boot` | Read-only. Loads every repo's glossary and ADR folder from `layout.md`, `workspace.yaml` and `GLOSSARY-MAP.md`, and reports where they disagree. |
| `/bedrock:grill` | Wrapper over Pocock's `grilling` and `domain-modeling`: loads the layout first, then sends glossary terms and ADRs to the right repo's folders. |
| `/bedrock:specify` | Turns the conversation into a spec. Each user story is its own file or tracker issue, and the spec holds only links. Adds Threat Model, Non-functional Requirements and Acceptance Criteria sections. |
| `/bedrock:spec-view` | Shows a spec and its linked stories as one document. Read-only, with an optional generated `spec.full.md`. |
| `/bedrock:decompose` | Breaks a spec into one-repo tracer-bullet tickets with typed edges (`merge` by default, `snapshot` and `release` only with a reason), human vs agent kinds, and story coverage. |
| `/bedrock:ship` | Opens the draft PRs for a finished spec or ticket set: one per repo, in merge order from the tickets' blocking edges, with developer-oriented bodies and sibling PRs linked. |

## What `setup` writes

```
docs/agents/layout.md          topology, glossary and ADR paths, repos (read by bedrock skills)
docs/agents/domain.md          what to read before exploring (Pocock's file name)
docs/agents/issue-tracker.md   the chosen tracker's operations (Pocock's file name)
GLOSSARY-MAP.md                one line per repo or context: glossary and ADR paths
.agents/workspace.yaml         multi-repo only: repo names, paths, roles
CLAUDE.md or AGENTS.md         an "## Agent skills" block pointing at the above
```

**Keep `GLOSSARY-MAP.md` and `layout.md` in agreement.** Pocock's skills find per-repo glossaries and ADR folders through `GLOSSARY-MAP.md`; in testing, `domain.md` alone did not move them. Bedrock's own skills read `layout.md`.

## Trackers

GitHub (`gh`), GitLab (`glab`), Jira (Atlassian MCP), Linear (Linear MCP), Orbit (`orbit` CLI), local files, and `other` (you describe it). Each adapter lives in `skills/setup/trackers/` and defines the same operations, so skills never name a tracker. Tested on GitHub (native sub-issues and `--blocked-by`) and local; Jira and Linear are ported from kinetic and not yet tested here. Orbit is tested on a scratch Board. GitLab is written from the `glab` docs and untested.

## The local tracker

Files under `.scratch/<feature>/`: `spec.md`, `stories/US-NN-*.md`, `issues/NN-*.md`. Every story and ticket carries front matter (`id`, `type`, `status`, `kind`, `repo`, `spec`, `parent`, `delivers`, `blocked_by` with edge types, `after`, `ships_with`, `related`, `touches`, `labels`, `assignee`, `updated_at`). The full schema is in `skills/setup/trackers/local.md`.

## Coming from kinetic

Skill names carry over where the job is the same (`specify`, `decompose`, `grill`, `setup`), but bedrock has no CLI, run directories, state files or gates. Nothing migrates automatically; here is what to do with each piece.

**Open runs.** Finish them in kinetic, or stop where they are. Bedrock cannot read `runs/<run-id>/` or its `.kinetic/state.json`. To continue the work in bedrock, take the spec and the open tickets (see below) and run `/bedrock:decompose` on the spec, or start from the tickets that are already in your tracker.

**Project config.** `<project>/.kinetic/config.json` and any repo-root `.kinetic.json` are not read. Run `/bedrock:setup` once per project instead: it asks for topology, tracker and doc locations and writes `docs/agents/`. Carry over by hand the tracker choice and its settings (for example the GitHub repo or Jira project), the label and status names (`names`), and each repo's path. Verify and setup commands and `pr_template` have no bedrock equivalent.

**Tickets.**
- GitHub, GitLab, Jira, Linear and Orbit tickets stay where they are. Point the matching adapter at the same repo, project or Board and bedrock reads them. Keep the label and status names the same, or set the adapter's `names` to what your tickets already use.
- Local-tracker tickets (`<run_dir>/issues/NN-<repo>-<slug>.md`) are a view of kinetic state, not a source of truth, and bedrock's local tracker uses a different layout (`.scratch/<feature>/`, see below). Copy the bodies you still need, or publish them to a real tracker.

**Skills with no bedrock version.** `map`, `discover`, `run`, `cleanup`, `catalog-*`, `bare-*`, `doctor`, `status`, `update`, `start`, `ask` and `implement` are dropped: they depend on run directories and state, or something else already does the job (`boot`, `setup`, Pocock's `tdd`, `claude plugin update`).

## Status

Version 0.1.0. Tested by running the skills headless against a scratch two-repo workspace and a private GitHub repo. `ship` was exercised end to end on a scratch two-repo workspace: local tracker, merge edge between repos, a `ships_with` group and an open human-ticket blocker, producing two linked draft PRs on GitHub. Not yet tested: the quiz step in `decompose` run interactively, the Jira and Linear adapters, and `gh` versions without `--parent` (the adapter describes a body-line fallback).

## License

Bedrock is MIT licensed (see `LICENSE`). `specify` and `decompose` are adapted from Matt Pocock's `to-spec` and `to-tickets` (MIT License); each says so at the top.
