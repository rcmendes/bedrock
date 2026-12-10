---
name: specify
description: "Turn the current conversation into a spec whose user stories are separate files (or tracker issues) that the spec points to, and publish it to the project's issue tracker. No interview, only synthesis."
disable-model-invocation: true
---

# Specify

Take the current conversation and codebase understanding and produce a spec. Do NOT interview the user; synthesize what you already know. If the conversation is too thin to fill a section, say which and stop.

Adapted from mattpocock/skills (`to-spec`), MIT License.

## Read first

- `docs/agents/layout.md`: topology, glossary and ADR paths, the repos. If missing, tell the user to run `/bedrock:setup` and stop.
- `docs/agents/domain.md`: which glossaries and ADRs to read. Use their vocabulary in the spec and respect the ADRs in the area.
- `docs/agents/issue-tracker.md`: the tracker's settings and operations (create, link, fetch). Follow them by name.

## Process

1. Explore the code the feature touches, in every repo it touches, if you haven't already.
2. Sketch the **seams** the feature will be tested at. Prefer existing seams, and the highest one possible; the ideal number is one. Check with the user that they match their expectations.
3. Write the stories first, then the spec that points at them (templates below).
4. Run the self-check, fix what fails.
5. Publish through the tracker adapter and report where the spec and stories live.

## Stories are separate

Each user story is its own artifact. The spec holds only a pointer to it, so a story can be edited, linked, assigned and tracked on its own.

- **Local tracker:** `.scratch/<feature>/stories/US-NN-<slug>.md`, numbered from `01`, with the front matter defined in `issue-tracker.md` (`type: story`, `spec: <feature>`). When you write or refresh `.scratch/<feature>/README.md`, read it first and follow its rule in `issue-tracker.md`: rewrite only the generated table, never the whole file.
- **Remote tracker:** one issue per story, created as a child of the spec issue (adapter: "create child"). The pointer is the issue reference.

Local story front matter sets `id: US-NN` (the number from the file name; tickets reference stories by it), `type: story`, `status: todo`, `spec`, and `repo` (the repo whose behaviour the story changes; multi-repo only; a story spanning two repos is split into one per repo). `spec-view` shows `repo` from it, so never leave it only in the notes.

A story file or issue:

```md
**As a** <actor>, **I want** <feature>, **so that** <benefit>.

## Notes
Edge cases, constraints or examples specific to this story. Omit when empty.
```

Write a long list that covers every aspect of the feature. One behaviour per story; split a story that needs "and".

## Spec template

Write `spec.md` (local) or the spec issue body (remote). Pocock's sections stay; the three marked NEW are required.

```md
## Problem Statement
The problem, from the user's perspective.

## Solution
The solution, from the user's perspective.

## User Stories
- [US-01 <title>](stories/US-01-<slug>.md)
- [US-02 <title>](stories/US-02-<slug>.md)

## Implementation Decisions
- Modules to build or change, and which repo each lives in
- Interfaces that change
- Architecture, schema, API contracts, specific interactions

## Testing Decisions
- What a good test is here (external behaviour only)
- Seams under test, and what each catches and misses
- Prior art in the codebase

## Threat Model            (NEW)
Assets, actors and trust boundaries, abuse cases, and the mitigation for each.

## Non-functional Requirements   (NEW)
Performance, availability, consistency and idempotency, observability, data retention and privacy, migration and rollback, compatibility.

## Acceptance Criteria     (NEW)
- [ ] Verifiable criterion that, with the others, means the feature is done

## Out of Scope

## Further Notes
```

Rules for the body:

- No file paths or code snippets in decisions; they go stale. Exception: a snippet from a prototype that encodes a decision more precisely than prose (state machine, schema, type shape). Keep only the decision-rich part and say it came from a prototype.
- Multi-repo: name the repo for every module and interface.
- The `## User Stories` section contains only links, one per story, and no prose.

## Self-check before publishing

- Every story link resolves to a file or issue that exists, and every story file is linked from the spec.
- The three NEW sections are present and not empty. Write "None, because <reason>" instead of leaving one blank.
- Each acceptance criterion could be checked by someone who hasn't read the conversation.
- Every module in Implementation Decisions names its repo (multi-repo only).

## Publish

Follow the operations in `issue-tracker.md`: "create slice parent" for the spec, "create child" for each story, then report the spec reference and each story reference. Do not close or modify any pre-existing parent issue.
