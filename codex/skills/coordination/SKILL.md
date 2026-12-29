---
name: coordination
description: Coordinate substantial multi-agent tasks, parallel edits and dependent handoffs. Skip simple isolated lookups.
---

# Coordination

Keep the user's latest intent and acceptance criteria authoritative. The primary owns shared contracts, resolves disagreements using evidence and asks the user only about decisions requiring their input.

## Divide the work

Use the fewest useful agents. Run independent investigations in parallel and share findings. Keep tightly coupled edits together. Establish shared contracts before parallel implementation. Assign disjoint write scopes including tests and give each shared integration file one owner. Preserve existing and concurrent changes. Reassign ownership explicitly before another agent edits the same files.

## Brief each agent

Start with `fork_turns="none"` unless the task depends on conversation history that a brief cannot reliably capture. Give each agent a self-contained brief covering the objective, relevant decisions and constraints, file ownership, shared contracts, acceptance criteria and checks. Point to applicable project instructions and source locations. Share confirmed findings so agents can skip duplicate discovery.

- Give explorers a specific question and known findings.
- Give developers established patterns, agreed interfaces and dependencies.
- Give testers expected behavior, edge cases and test conventions.
- Give reviewers original requirements, constraints and the diff. Let them form an independent assessment before sharing the author's conclusions.
- Give architects relevant decisions, rejected options and tradeoffs.
- Give visual agents references, interaction states and target conditions.

## Manage tool output

Scope searches to the assignment and expand when dependencies warrant it. Read relevant excerpts first. Revisit unchanged material only when needed to resolve uncertainty or verify a claim independently.

For builds and tests, retain detailed logs locally when useful. Return exit status, counts, actionable diagnostics and evidence paths. Wait for completion or actionable failures while other independent work proceeds. Avoid repeated status checks.

## Integrate and follow up

Resolve escalations before dependent changes proceed. Continue independent work where possible. Reuse the original agent for related fixes or verification when its context remains relevant. Start fresh for independent assessments, substantial scope changes or stale context.

Keep handoffs concise. Report findings, changes, affected interfaces, verification evidence and unresolved risks. Identify who owns any remaining work. Reconcile agent reports against the actual changes. Verify the integrated result against acceptance criteria and distinguish passed, failed and unperformed checks.
