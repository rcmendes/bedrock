# Work tracking

Optional. Records a ticket's progress while it is being built, so another agent can pick it up. Access: the `orbit` CLI, same Board and `orbit_dir` setting as `issue-tracker.md`. `<key>` is the ticket reference and `<name>` the agent identity, the same on every call. Never edit Orbit's files directly.

## Operations

### claim
`orbit claim <key> --by <name>`. Starts a lease (30 minutes by default). Refused when the ticket has an open question, an unfinished blocker, or a hold label: report that, do not force it.

### claim in worktree
`orbit claim <key> --by <name> --worktree`: also creates `.worktrees/<key>` on branch `ticket/<key>` in the ticket's repo, started at the local default branch. Add `--base <ref>` to start it at another ref, for example a spec's integration branch; the ref must resolve or the claim fails before claiming. An existing `ticket/<key>` branch and its commits are kept, and its worktree is reused. Work inside that folder.

### heartbeat
`orbit heartbeat <key> --by <name>`. Extends the lease; run it between steps of long work.

### checkpoint
`orbit checkpoint <key> --by <name> --progress "<what is done> @<sha>" --next "<next action>"`. End the progress with `@` and the short sha of the commit it describes. Each call replaces the previous checkpoint; omitted fields keep their value. It survives release and takeover.
- Blocker: `--blocker "<what stops the work>"`.
- Resolved: `--clear-blocker`. Use `--clear-next` to drop the next action.
- Not allowed on a done or cancelled ticket; use `comment` there.

### ask
`orbit ask <key> "<question>" --by <name>`. Blocks the ticket until a human answers, so stop work on it and say so. Ask only what the ticket, spec, glossary and ADRs cannot settle.

### answer
`orbit answer <key> "<answer>" --by <name>`. Records the reply and lifts the block; the ticket returns to its earlier status. Errors when no question is open. Then `claim` again if the lease merely lapsed; use `takeover` only when someone else holds it or it is stale.

### finish
`orbit done <key> --by <name> --comment "<note>"`. Completes the ticket and releases the claim; run it after the work is merged and the tracker is closed.

### takeover
For a ticket whose claim is stale or whose agent is gone.
1. `orbit show <key> --json`: read the checkpoint (progress, `@<sha>`, next, blocker).
2. `orbit claim <key> --by <name> --steal`; add `--worktree` if the folder is gone.
3. In the worktree, run `git status` and `git log`. Compare `git log` with the checkpoint's `@<sha>`; commits past it are unrecorded work, so read them before continuing.
4. If the folder was deleted, run `git worktree prune`, then claim with `--worktree` again; the branch and its commits survive.
5. Never reset, clean or discard a dirty tree: uncommitted changes are the previous agent's work. Read them, then continue or commit them.
6. Record a checkpoint with `--progress "taken over @<sha>"` before new work.
