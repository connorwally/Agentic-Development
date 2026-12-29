"""Local Git worktree lifecycle. Run without --apply to preview."""
import argparse
import os
from pathlib import Path
import subprocess
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(path, *args, optional=False):
    result = subprocess.run(["git", "-C", str(path), *args], text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        if optional and result.returncode == 1:
            return None
        raise ValueError(f"{path}: git {args[0]} failed\n{result.stderr}{result.stdout}")
    return result.stdout.rstrip("\n")


def check_clean(path, ignored=False):
    status = git(path, "status", "--porcelain", "-uall", "--ignore-submodules=none",
                 *(["--ignored=matching"] if ignored else []))
    require(not status, f"Preserving changes or local files in {path}\n{status[:600]}")
    directory = Path(git(path, "rev-parse", "--absolute-git-dir"))
    for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                   "rebase-apply", "sequencer", "BISECT_START"):
        require(not (directory / marker).exists(), f"{path}: {marker} in progress")


def trees(path):
    return [dict(item.partition(" ")[::2] for item in record.split("\0"))
            for record in git(path, "worktree", "list", "--porcelain", "-z").split("\0\0")
            if record]


def plan(path, args):
    require(Path(git(path, "rev-parse", "--show-toplevel")).resolve() == path,
            f"Supply the repository root: {path}")
    entries = trees(path)
    main = Path(entries[0]["worktree"]).resolve()
    remotes = git(path, "remote").splitlines()
    remote = "origin" if "origin" in remotes else next(iter(remotes), "")
    require(len(remotes) <= 1 or remote == "origin", "Ambiguous remote")
    if remote:
        line = git(path, "ls-remote", "--symref", remote, "HEAD").splitlines()
        require(line and line[0].startswith("ref: refs/heads/"), "Unknown default branch")
        base = line[0].split()[1].removeprefix("refs/heads/")
        git(path, "fetch", "--no-tags", "--no-recurse-submodules", remote,
                f"refs/heads/{base}:refs/remotes/{remote}/{base}")
    else:
        base = entries[0].get("branch", "").removeprefix("refs/heads/")
    require(base, "Cannot identify default branch")
    target = "refs/heads/" + base
    local = git(path, "rev-parse", "--verify", target)
    tip = local
    if remote and args.action != "cleanup":
        upstream = git(path, "rev-parse", f"refs/remotes/{remote}/{base}")
        if git(path, "merge-base", "--is-ancestor", local, upstream, optional=True) is not None:
            tip = upstream
        else:
            git(path, "merge-base", "--is-ancestor", upstream, local)

    if args.action == "create":
        name = args.name
        require(name and not name.startswith("-") and name != "HEAD", "Provide a branch name")
        git(path, "check-ref-format", "refs/heads/" + name)
        require(git(path, "show-ref", "--verify", "--quiet", "refs/heads/" + name,
                    optional=True) is None, f"Branch already exists: {name}")
        root = main.with_name(main.name + "-Worktrees")
        dest = root / name / main.name
        require(dest.resolve() == dest and not os.path.lexists(dest), f"Unsafe or occupied: {dest}")
        print(f"{main}: {base}@{tip[:10]} -> {name} in {dest}")
        return lambda: git(main, "worktree", "add", "-b", name, str(dest), tip)

    branch_only = args.action == "cleanup" and args.name
    feature = "refs/heads/" + args.name if branch_only else git(path, "symbolic-ref", "HEAD")
    git(main, "check-ref-format", feature)
    name = feature.removeprefix("refs/heads/")
    require(feature != target, f"Refusing default branch {base}")
    head = git(path, "rev-parse", "--verify", feature)
    if args.action == "cleanup":
        require(entries[0].get("branch") == target, f"Primary checkout must be on {base}")
        entry = next((e for e in entries if e.get("branch") == feature), None)
        if branch_only:
            require(not entry, "Branch still checked out. Supply its worktree path instead.")
        else:
            require(main != path and entry and "locked" not in entry, "Missing or locked worktree")
            check_clean(path, True)
            print(f"Remove worktree {path}")
        require(git(main, "merge-base", "--is-ancestor", head, local, optional=True) is not None,
                f"{name} is not merged into local {base}")
        published = git(main, "ls-remote", "--heads", remote, feature) if remote else ""
        if published:
            require(git(main, "remote", "get-url", "--push", "--all", remote) ==
                    git(main, "remote", "get-url", remote), "Different push destination")
            oid = published.split()[0]
            upstream = git(main, "rev-parse", f"refs/remotes/{remote}/{base}")
            for commit, destination in [(head, upstream), (oid, head), (oid, upstream)]:
                require(git(main, "merge-base", "--is-ancestor", commit, destination,
                            optional=True) is not None,
                        f"Preserving {remote}/{name}: remote work differs or merge not pushed to {base}")
            print(f"Delete {remote}/{name}@{oid[:10]} merged into {remote}/{base}")
        print(f"Delete local {name}@{head[:10]} merged into {base} in {main}")
        def remove():
            require(git(main, "rev-parse", feature) == head and
                    git(main, "symbolic-ref", "HEAD") == target, "Branch changed")
            git(main, "merge-base", "--is-ancestor", head, target)
            if not branch_only:
                check_clean(path, True)
                require(git(path, "symbolic-ref", "HEAD") == feature, "Source changed")
            if published:
                git(main, "push", "--no-follow-tags", f"--force-with-lease={feature}:{oid}",
                    remote, ":" + feature)
            if not branch_only:
                git(main, "worktree", "remove", str(path))
            require(git(main, "rev-parse", feature) == head, "Branch changed")
            git(main, "branch", "-d", "--", name)
        return remove

    check_clean(path)
    entry = next((e for e in entries if e.get("branch") == target), None)
    require(entry, f"Check out {base} in a separate worktree first")
    dest = Path(entry["worktree"])
    check_clean(dest)
    git(dest, "merge-tree", "--write-tree", tip, head)
    print(f"{name}@{head[:10]} -> {base}@{tip[:10]} in {dest}")
    def merge():
        check_clean(path)
        check_clean(dest)
        require(git(dest, "symbolic-ref", "HEAD") == target and
                git(dest, "rev-parse", "HEAD") == local and
                git(path, "rev-parse", "HEAD") == head, "Branch changed")
        flags = ["merge", "--no-autostash", "--no-overwrite-ignore", "--no-edit"]
        if tip != local:
            git(dest, *flags, "--ff-only", tip)
        print(git(dest, *flags, "--ff", head))
        git(dest, "merge-base", "--is-ancestor", head, "HEAD")
    return merge


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["create", "merge", "cleanup"])
    parser.add_argument("--name", help="branch for create or branch-only cleanup")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("roots", nargs="+", type=Path)
    args = parser.parse_intermixed_args()
    try:
        paths = [p.resolve() for p in args.roots]
        require(len(set(paths)) == len(paths), "Duplicate repository")
        actions = [plan(p, args) for p in paths]
        if args.apply:
            for action in actions:
                action()
        else:
            print("Preview only. Remote tracking refs may have been fetched.")
    except (ValueError, OSError) as error:
        sys.exit(str(error))
