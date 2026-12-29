# Standalone Codex setup

These files are optional. The [planning plugin](../README.md) already provides
`$pathfinder` and `$grill`. The files here work independently of that plugin.

## Roles and instructions

The [global instructions](AGENTS.md) describe when to delegate and how to
combine results. The [agent profiles](agents/) provide seven roles.

| Role | Responsibility |
| --- | --- |
| `architect` | Compare designs and flag changes to shared contracts. |
| `developer` | Implement a feature or fix and verify it. |
| `explorer` | Trace callers and dependencies without editing files. |
| `lead` | Coordinate a bounded task with an explicit worker budget. |
| `reviewer` | Check for regressions, correctness issues and missing tests. |
| `tester` | Write focused tests and verify expected behavior. |
| `visual` | Inspect the rendered interface and interactions. |

Review the files before installing them. From the repository root on macOS
or Linux, copy the profiles and coordination skill into a default Codex home.
These commands skip existing files. Merge any local versions manually.

```sh
mkdir -p "$HOME/.codex/agents" "$HOME/.codex/skills"
cp -n codex/agents/*.toml "$HOME/.codex/agents/"
cp -n codex/AGENTS.md "$HOME/.codex/AGENTS.md"
cp -Rn codex/skills/coordination "$HOME/.codex/skills/"
```

The profiles leave model selection to your account and local settings.
[config.example.toml](config.example.toml) contains the shared reasoning
default. Merge the settings you want into `~/.codex/config.toml`. Keep your
existing permissions, trusted projects, connections and credentials local.

## Development skills

Copy the directories you want from [skills/](skills/) into `~/.codex/skills/`.
For example, to add the read-only review and handoff workflows, run

```sh
cp -Rn codex/skills/review codex/skills/handoff "$HOME/.codex/skills/"
```

| Skill | Purpose |
| --- | --- |
| `$coordination` | Assign ownership, coordinate checks and integrate parallel work. |
| `$companion` | Work through a GitHub issue with the user driving the implementation. |
| `$handoff` | Summarize unfinished work for a new session. |
| `$review` | Review the current diff or a feature branch. |
| `$clean` | Simplify a selected piece of code while preserving behavior. |
| `$worktree` | Create an isolated Git branch and linked checkout. |
| `$merge` | Integrate a feature into the local default branch. |
| `$cleanup` | Retire a merged worktree and its local and remote feature branches. |
| `$sweep` | Identify independent cleanups and track a bounded queue of pull requests. |

Install `worktree` with `merge` or `cleanup`. They share a
[Python helper](skills/worktree/scripts/workflow.py) that previews operations
when you omit `--apply`. A preview can fetch remote tracking refs.
**Cleanup can delete a remote feature branch.**

Install `clean` with `sweep`. Start with `$sweep preview` for a read-only list.
**An explicit `$sweep` run can push branches and open pull requests.** Its
queue helper uses POSIX file locking and requires an authenticated GitHub CLI.
The Git helpers use Python 3.9+ and Git. Start a fresh session after setup.

## Optional Cognita signature

The [example](examples/cognita/) pairs a signature with a session hook.
Follow these steps only if you want both.

1. Append the contents of [signature.md](examples/cognita/signature.md) to
   `~/.codex/AGENTS.md`.
2. Copy [cognita.py](examples/cognita/hooks/cognita.py) to
   `~/.codex/hooks/cognita.py`. Make sure `python3` is on the hook's PATH.
3. Merge the `SessionStart` entry from [hooks.json](examples/cognita/hooks.json)
   into `~/.codex/hooks.json`. Review the command before enabling it.

The hook keeps session IDs and compaction counts in `counts.sqlite3` beside
the installed script. Keep that database local. It contains no message text.
The example runs from the default home directory. Adjust the command and
skill helper paths if you use a different Codex home.
