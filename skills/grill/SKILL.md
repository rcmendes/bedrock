---
name: grill
description: "Stress-test a plan or design in a bedrock workspace: loads the repo layout, then runs Pocock's grilling and domain-modeling so glossary terms and ADRs land in the right repo. Use instead of plain grilling when the project has a docs/agents/layout.md."
---

# Grill

Thin wrapper. It adds the workspace layout; the interview rules and the glossary and ADR formats stay Pocock's.

## Steps

1. Invoke the `bedrock:boot` skill with the Skill tool, and do not substitute reading the files yourself: boot also checks the paths on disk, runs the standards check and loads the glossaries. Surface any mismatch it reports before interviewing; the user decides which source is right. If boot reports `layout.md` missing, say so, point at `/bedrock:setup`, and fall back to plain `grilling`, skipping step 2.
2. If the plan touches existing code (skip for greenfield), dispatch a sub-agent to read the repos `layout.md` names and return a short summary: boundaries, key terms, and anything that contradicts the glossary. Use the summary to shape questions; never pull raw files into this context.
3. Invoke the `grilling` skill and run the interview as it defines. When a question touches existing behaviour, have a sub-agent check the code first and cite what it found in your recommended answer.
4. When a term is settled or a hard-to-reverse decision is made, invoke `domain-modeling` to write it. Choose the destination by the repo or context the term or decision belongs to, from `layout.md`: that context's `glossary` file and `adr` folder, never a single root file in multi-repo or monorepo. A term or decision spanning several repos goes to the repo that owns it, with a one-line pointer in the others; ask the user when ownership is unclear.
5. If the user gave an existing spec issue, link each ADR, research note or prototype written during the grill from it with the optional operation "link artifact" (gated as in `skills/setup/trackers/README.md`, "Optional operations"). With no spec, link nothing; `/bedrock:specify` links them once the spec exists.

Add no interview rules, question formats or file formats here.
