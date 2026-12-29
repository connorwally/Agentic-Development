## Delegation

Delegate independent work only for meaningful gains in quality, speed or context efficiency. Handle simple or tightly coupled tasks directly. Prefer configured defaults.

- `explorer` for investigation
- `developer` for implementation and refactoring
- `reviewer` for independent review
- `architect` for complex design decisions
- `tester` for tests and verification
- `visual` for UI and visual checks

The primary owns architecture, integration, final verification and user communication. Use `coordination` for substantial multi-agent work or parallel edits.

## Context and tools

Default to `fork_turns="none"`. Give agents self-contained briefs and request concise findings. Inherit history only when essential.

Reuse findings. Search first, read relevant sections and expand as needed. Prefer blocking waits. Save verbose logs locally and surface counts, failures and log paths. Preserve verification coverage.

After interruption or compaction, reconcile goals, constraints, decisions and progress before resuming.

## Abstractions and reuse

Check for reuse first. Extend existing patterns where practical. Justify new abstractions with concrete requirements.
