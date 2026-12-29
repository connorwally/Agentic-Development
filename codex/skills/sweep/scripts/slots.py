"""Check the sweep review queue and guard PR creation across linked worktrees."""

import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import quote

PREFIX = "sweep/"
QUERY = """
query($owner: String!, $repo: String!, $endCursor: String) {
  repository(owner: $owner, name: $repo) {
    nameWithOwner
    pullRequests(first: 50, states: OPEN, after: $endCursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        id number headRefName headRefOid isCrossRepository viewerDidAuthor
        reviews(last: 100, states: [APPROVED, CHANGES_REQUESTED, COMMENTED, DISMISSED]) {
          nodes { author { __typename } submittedAt }
          totalCount
        }
      }
    }
  }
}
"""


def output(*args):
    return subprocess.check_output(args, text=True, timeout=90).strip()


def queue_dir():
    return Path(output("git", "rev-parse", "--git-common-dir")) / "codex-sweep"


def has_review(repo, pr):
    reviews = pr["reviews"]
    for review in reviews["nodes"]:
        if review["submittedAt"] and (review["author"] or {}).get("__typename") == "User":
            return True
    if reviews["totalCount"] <= len(reviews["nodes"]):
        return False
    # An older human review may have been buried by automated reviews.
    path = f'repos/{repo}/pulls/{pr["number"]}/reviews?per_page=100'
    pages = json.loads(output("gh", "api", path, "--paginate", "--slurp"))
    return any(r["state"] in ("APPROVED", "CHANGES_REQUESTED", "COMMENTED", "DISMISSED")
               and r["submitted_at"] and (r["user"] or {}).get("type") == "User"
               for page in pages for r in page)


def snapshot(limit, acknowledged):
    pages = json.loads(output("gh", "api", "graphql", "--paginate", "--slurp",
                              "-F", "owner={owner}", "-F", "repo={repo}", "-f", "query=" + QUERY))
    if not pages or any(page.get("errors") for page in pages):
        raise ValueError("Incomplete GitHub response")
    repo = pages[0]["data"]["repository"]["nameWithOwner"]
    pending, reviewed, markers = {}, {}, {}
    directory = queue_dir()
    for page in pages:
        project = page["data"]["repository"]
        if project["nameWithOwner"] != repo:
            raise ValueError("Repository changed during pagination")
        pulls = project["pullRequests"]
        for pr in pulls["nodes"]:
            branch = pr["headRefName"]
            if pr["isCrossRepository"] or not pr["viewerDidAuthor"] or not branch.startswith(PREFIX):
                continue
            number = pr["number"]
            # The GitHub node ID identifies this PR even if a branch name is reused.
            markers[number] = directory / ("reviewed-" + quote(pr["id"], safe=""))
            seen = number in acknowledged or markers[number].is_file() or has_review(repo, pr)
            (reviewed if seen else pending)[number] = dict(branch=branch, head=pr["headRefOid"])
    if pulls["pageInfo"]["hasNextPage"]:
        raise ValueError("Incomplete GitHub pagination")
    if acknowledged:
        if set(acknowledged).difference(markers):
            raise ValueError("Only acknowledge this account's open sweep PRs")
        directory.mkdir(exist_ok=True)
        for number in acknowledged:
            markers[number].touch()
    return dict(repository=repo, limit=limit, available=max(0, limit - len(pending)),
                pending=pending, reviewed=reviewed)


def create(args, body):
    branch = output("git", "branch", "--show-current")
    if not branch.startswith(PREFIX) or not body.strip() or not args.title.strip():
        raise ValueError("Expected a sweep/ branch, title and body")
    # Serialise the final count and create across worktrees of this clone.
    directory = queue_dir()
    directory.mkdir(exist_ok=True)
    with (directory / "publish.lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        state = snapshot(args.max_open, args.reviewed)
        print(json.dumps(state), flush=True)
        if any(row["branch"] == branch for key in ("pending", "reviewed") for row in state[key].values()):
            raise ValueError("This branch already has an open PR")
        if not state["available"]:
            return 3
        repo = state["repository"]
        remote = output("gh", "api", f"repos/{repo}/git/ref/heads/{quote(branch)}", "--jq", ".object.sha")
        if remote != output("git", "rev-parse", "HEAD"):
            raise ValueError("The published branch differs from local HEAD")
        subprocess.run(["gh", "pr", "create", "--repo", repo, "--base", args.base,
                        "--head", branch, "--title", args.title, "--body-file", "-"],
                       input=body, text=True, check=True)
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-open", type=int, default=5, help="maximum awaiting review (default 5)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--reviewed", type=int, action="append", default=[], metavar="PR",
                      help="remember an explicit user review acknowledgment in this clone")
    mode.add_argument("--wait", action="store_true", help="wait up to ten minutes for capacity")
    mode.add_argument("--create", action="store_true", help="open a ready PR using the body on stdin")
    parser.add_argument("--base")
    parser.add_argument("--title")
    args = parser.parse_args()
    if args.max_open < 1 or any(n < 1 for n in args.reviewed):
        parser.error("Supply positive integers")
    if args.create:
        if not args.base or not args.title or sys.stdin.isatty():
            parser.error("Creation requires --base, --title and a body on stdin")
        return create(args, sys.stdin.read())
    deadline = time.monotonic() + 600
    while True:
        state = snapshot(args.max_open, args.reviewed)
        if not args.wait or state["available"] or time.monotonic() >= deadline:
            print(json.dumps(state))
            return 0
        time.sleep(120)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Sweep queue unavailable. Check GitHub before retrying. {exc}")
