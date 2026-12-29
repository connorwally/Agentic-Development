---
name: clean
description: Refactor a selected file, class, folder, feature or diff for readability, cohesive responsibilities and simpler APIs while preserving behaviour. Use for targeted source code cleanup. Excludes Git worktree, branch and build artifact cleanup.
---

# Clean up code

Make the changes and verify them unless the user asks only for analysis or a plan. Aim for code that a reader can follow from a real call site to the result with as few concepts as the behaviour requires.

## Establish scope and behaviour

- Resolve the target from the request or current selection. If unclear, ask which code to clean. Limit adjacent edits to the callers, wiring and tests needed for the refactor. Preserve unrelated work.
- Read local guidance, nearby implementations and relevant tests. Trace a representative use through the code. Identify who owns the state, which rules must hold and where side effects occur.
- Check for consumers beyond direct references, including framework callbacks, serialized fields, network messages and persisted data. Preserve external contracts and observable behaviour, including failure cases and ordering. Flag suspected bugs separately.
- Run focused checks before risky changes when practical. Where important behaviour is unclear or uncovered, capture it in a focused test through an existing entry point before moving it.

## Simplify from the caller inward

- Read the call sites as examples of the API. Give common operations intent-revealing names. Hide incidental setup, ambiguous flags and repeated sequences behind the owner of the rule. Make required inputs and outcomes clear. Update affected internal callers together.
- Prefer local simplifications first. Use domain names, flatten nested control flow, separate decisions from side effects and remove redundant paths. Consolidate duplication when it represents the same rule. Check indirect uses before removing apparently dead code.
- Extract a class when a distinct responsibility has its own rules, state or dependencies and a narrow interface makes the original flow easier to read. Move the behaviour with the data it protects. Reuse a suitable existing owner first. Keep a local step as a method when splitting it would mostly add forwarding, shared mutable state or extra navigation.
- For example, if a controller calculates a price in several paths and also charges the player, let a pricing rule own the calculation and keep charging in one place. If the calculation is a single clear expression used once, leave it inline.

## Verify the result

Re-read the changed call sites and implementation together. Remove abstractions that only shift complexity to the caller. Stop when further edits would be cosmetic or speculative. Leave already clear code alone.

Run the relevant tests and build or static checks for the affected code and its consumers. Review the diff for scope and unintended behaviour changes. Summarise what became simpler, any API or ownership changes, and what was verified or remains uncertain.
