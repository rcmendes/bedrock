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

Skill names carry over where the job is the same (`specify`, `decompose`, `setup`), but bedrock has no CLI, run directories, state files or gates. Existing kinetic runs and projects do not migrate. Kinetic skills with no bedrock equivalent yet (`grill`, `map`, `ship`, `discover`, `run`, `cleanup`, `catalog-*`) are not available here.

## Status

Version 0.1.0. Tested by running the skills headless against a scratch two-repo workspace and a private GitHub repo. Not yet tested: the quiz step in `decompose` run interactively, the Jira and Linear adapters, and `gh` versions without `--parent` (the adapter describes a body-line fallback).

## License

Bedrock is MIT licensed (see `LICENSE`). `specify` and `decompose` are adapted from Matt Pocock's `to-spec` and `to-tickets` (MIT License); each says so at the top.
