# Tracker adapters

One file per tracker. `bedrock:setup` copies the chosen adapter's operations into the project's `docs/agents/issue-tracker.md` and records its settings there (for example `github_repo`, or `jira_project`).

Every adapter defines the same operations (`orbit.md` also carries the four sections Pocock's stock skills look up by heading), so skills never name a tracker: create spec, create child, link blocker, link after, link ships-with, link related, set kind, move status, assign to user, fetch, comment, ticket reference. Label and status names come from the adapter's "Default names" block.

| Adapter | Access |
|---|---|
| `github.md` | `gh` CLI |
| `gitlab.md` | `glab` CLI |
| `jira.md` | Atlassian MCP |
| `linear.md` | Linear MCP |
| `orbit.md` | `orbit` CLI |
| `local.md` | files under `.scratch/<feature>/` |
| `other.md` | the user's own description |

The GitLab adapter is written from the `glab` docs and untested.

A tracker that supports work tracking may also ship `<tracker>.work-tracking.md` (today only `orbit.work-tracking.md`). Setup copies it to `docs/agents/work-tracking.md` when the user opts in. Its operations: claim, claim in worktree, heartbeat, checkpoint, ask, answer, finish, takeover.
