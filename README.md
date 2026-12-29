# Agentic Workflows

This repository includes a Codex marketplace for GitHub planning and a
[standalone Codex setup](codex/README.md) with seven agent roles, nine
development skills and an optional session hook. Install either or both.
The marketplace commands below install only the planning plugin.

## Included skills

- `$pathfinder`: Use project docs, ADRs, and code to turn an ambiguous initiative into dependency-aware, agent-ready GitHub issues.
- `$grill`: Check an issue against project docs and ADRs, then resolve missing decisions before implementation.

## Install

Register the GitHub-backed marketplace on each device:

```powershell
codex plugin marketplace add connorwally/Agentic-Development --ref main
codex plugin add agentic-workflows@connor-personal
```

Start a new Codex thread after installation, then invoke a skill explicitly:

```text
$pathfinder
$grill 123
```

Authenticate the GitHub connector separately on each device. Credentials are not bundled with the plugin.

## Update

After changes are pushed to `main`, refresh and reinstall:

```powershell
codex plugin marketplace upgrade connor-personal
codex plugin add agentic-workflows@connor-personal
```

Start a new thread to pick up the updated skills.
