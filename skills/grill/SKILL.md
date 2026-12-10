---
name: grill
description: "Stress-test a plan or design in a bedrock workspace: loads the repo layout, then runs Pocock's grilling and domain-modeling so glossary terms and ADRs land in the right repo. Use instead of plain grilling when the project has a docs/agents/layout.md."
---

# Grill

Thin wrapper. It adds the workspace layout; the interview rules and the glossary and ADR formats stay Pocock's.

## Steps

1. Run `/bedrock:boot`, or follow its steps: read `docs/agents/layout.md` and `GLOSSARY-MAP.md` (and `.agents/workspace.yaml` for multi-repo). Surface any mismatch it reports before interviewing; the user decides which source is right.
2. Invoke the `grilling` skill and run the interview as it defines.
3. When a term is settled or a hard-to-reverse decision is made, invoke `domain-modeling` to write it. Choose the destination by the repo or context the term or decision belongs to, from `layout.md`: that context's `glossary` file and `adr` folder, never a single root file in multi-repo or monorepo. A term or decision spanning several repos goes to the repo that owns it, with a one-line pointer in the others; ask the user when ownership is unclear.
4. If `layout.md` is missing, say so, point at `/bedrock:setup`, and fall back to plain `grilling`.

Add no interview rules, question formats or file formats here.
