# Tracker adapter: Orbit

Access: the `orbit` CLI. No required setting; the Board is found from the working directory (see `orbit --help`). If the project's Board lives elsewhere, record `orbit_dir` and pass `--dir <orbit_dir>` on every call. Pass `--json` when you parse output: `data.key` is the issue reference, `meta.matched` says whether a create hit an existing source key. Never edit Orbit's files directly.

Hierarchy: the default Board orders `epic` > `story`/`task`/`bug` > `sub-task`. The spec issue is an `epic` and its tickets are `task`s, so always pass `--type task` on a ticket (`--parent` alone files a `sub-task`). Stories are headings inside the spec body, never issues. A Board with a custom `board.hierarchy` needs the types changed to match.

Body limit: none

I found no limit on issue bodies in Orbit's source; the 16 KiB `MAX_BODY` there is the board-view HTTP request limit, not issue bodies. This was read from the source, not tested against a Board.

Markdown: bodies are stored as given. Always pass them with `--body-file -` on stdin, never shell-escaped. How Orbit renders them is tracked in ORBIT-224.

Source keys: every create passes `--source-key bedrock:<feature>:<id>`, where `<id>` is `spec` for the spec issue or the ticket id from the decomposition (for example `bedrock:export-statements:01-export-endpoint`). A repeated create with the same key returns the existing issue unchanged (`meta.matched: true`) instead of making a duplicate, so a retry after a failure is safe: re-run the whole step and keep the returned `data.key`. Keys are unique per Board, so keep `<feature>` in them.

## Operations

### create spec
`orbit add "<title>" --type epic --source-key bedrock:<feature>:spec --body-file -` with the whole spec (stories inline) on stdin. Keep `data.key` as the parent reference.

### create child
`orbit add "<title>" --type task --parent <parent-key> --source-key bedrock:<feature>:<ticket-id> --label <names.kind.agent|human> --body-file -`, body on stdin: What to build, then a `- [ ]` acceptance checklist.

### link blocker
`orbit depend <blocked-key> <blocker-key>`: the blocked issue is not ready until the blocker is done or cancelled. Also add the edge label: `orbit label add <blocked-key> <names.edge.<snapshot|merge|release>>`. Cycles are rejected; report that to the user.

### link after
`orbit link add <later-key> --type after --to <earlier-key>`. Custom link types are non-blocking.

### link ships-with
Add the label `names.ships_with` with `<group>` substituted: `orbit label add <key> <label>` on every issue in the group.

### link related
`orbit link add <key> --type relates-to --to <other-key>`.

### set kind
`orbit label add <key> <names.kind.agent|human>` and `orbit label remove <key> <the other one>`. Both are idempotent.

### move status
Orbit has its own workflow, so status is native, not a label.
- `todo`: `orbit reopen <key>` if done or cancelled; `orbit transition <key> promote` if deferred.
- `running`: `orbit assign <key> --to <name> --kind agent` (no lease) or `orbit claim <key> --by <name>` (lease; then `orbit heartbeat`).
- `done` and `merged`: `orbit done <key> --by <name> --comment "<note>"`. A parent with open children is refused; never use `--force`, it cancels the children.
- `blocked`: add the blocker with `link blocker` when it is another issue. For anything else, `orbit transition <key> defer` and comment why; undo with `promote`.

### assign to user
`orbit assign <key> --to <user>`. The default kind is `human`, which fits human tickets.

### fetch
`orbit show <key> --json`: title, body, status, labels, links, parent, comments. To list work: `orbit list --json`, or `orbit tree <parent-key>` for a slice.

### comment
`orbit comment add <key> --body-file -`.

### ticket reference
The issue key (for example `BOARD-12`) in PR bodies. Keys are stable; the lowercase `id` works too.

## Fallbacks

If `--parent` is refused as `INVALID_TYPE`, the Board's hierarchy differs: read `orbit show <parent-key>`, pick a child type below the parent's, and pass `--type`. Say so in the run log.

## Optional operations

None.

## Default names

```json
{
  "kind": {"agent": "kind:agent", "human": "kind:human"},
  "edge": {"snapshot": "edge:snapshot", "merge": "edge:merge", "release": "edge:release"},
  "after": "after",
  "ships_with": "ships-with:<group>",
  "related": "relates-to",
  "status": {"todo": "ready", "running": "in_progress", "done": "done", "merged": "done", "blocked": "todo"}
}
```
