---
name: grill
description: "Stress-test a plan or design in a bedrock workspace: loads the repo layout, then runs Pocock's grilling and domain-modeling so glossary terms and ADRs land in the right repo. Use instead of plain grilling when the project has a docs/agents/layout.md."
---

# Grill

Thin wrapper. It adds the workspace layout; the interview rules and the glossary and ADR formats stay Pocock's.

## Steps

1. Run `/bedrock:boot`, or follow its steps: read `docs/agents/layout.md` and `GLOSSARY-MAP.md` (and `.agents/workspace.yaml` for multi-repo). Surface any mismatch it reports before interviewing; the user decides which source is right. If `layout.md` is missing, say so, point at `/bedrock:setup`, and fall back to plain `grilling`, skipping step 2.
2. If the plan touches existing code (skip for greenfield), dispatch a sub-agent to read the repos `layout.md` names and return a short summary: boundaries, key terms, and anything that contradicts the glossary. Use the summary to shape questions; never pull raw files into this context.
3. Invoke the `grilling` skill and run the interview as it defines. When a question touches existing behaviour, have a sub-agent check the code first and cite what it found in your recommended answer.
4. When a term is settled or a hard-to-reverse decision is made, invoke `domain-modeling` to write it. Choose the destination by the repo or context the term or decision belongs to, from `layout.md`: that context's `glossary` file and `adr` folder, never a single root file in multi-repo or monorepo. A term or decision spanning several repos goes to the repo that owns it, with a one-line pointer in the others; ask the user when ownership is unclear.

Add no interview rules, question formats or file formats here.
