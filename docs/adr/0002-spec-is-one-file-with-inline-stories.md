# A spec is one file with its user stories inline

A spec is a single file (local `spec.md`) or a single tracker issue, and each user story is a `### US-NN <title>` heading inside it. Earlier, each story was its own file or issue and the spec held only pointers. Tickets, not stories, are what gets built, so a story needs no identity of its own beyond its id. Pointers also forced a `spec-view` step to reassemble the spec, and many drift checks to keep the pointers, story files and tickets in agreement. Tickets name stories by `US-NN` in `parent` and `delivers`, and `ship` finds a spec's tickets by those ids.

Consequences:

- Tracker body limits apply to the whole spec. Each adapter records its limit (GitHub: unverified, believed ~65,536 characters; GitLab: ~1,000,000 characters from its docs); `specify` warns near it, stops over it, and never truncates.
- A story has no status. Progress is read from its tickets.
- The old layout (separate story files or issues behind a pointer spec) is unsupported and not migrated.

Considered and rejected: keeping separate story files or issues. It gave each story a status and a tracker page, but at the cost of the pointer and drift machinery above, for something nothing builds directly.
