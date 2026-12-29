"""Find leads in a Git snapshot without checking it out or executing project code."""

import argparse
from collections import Counter
import os
from pathlib import PurePosixPath
import re
import subprocess

EXTENSIONS = set(".cs .fs .py .ts .tsx .js .jsx .java .kt .go .rs .swift .c .h .cpp .hpp "
                 ".rb .php .scala .lua .gd .vue .svelte .sh .ps1 .sql".split())
SKIP_DIRS = set("vendor vendors node_modules thirdparty third-party third_party migrations "
                "generated __generated__ dist obj".split())
WINDOW = 6


def git(*args):
    return subprocess.check_output(["git", *args])


def sources(revision, paths):
    entries = git("ls-tree", "-rlz", revision, "--", *paths)
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as reader:
        for entry in entries.split(b"\0"):
            if not entry.startswith(b"100"):
                continue
            meta, raw = entry.split(b"\t", 1)
            _, _, oid, size = meta.split()
            path = os.fsdecode(raw)
            lower = path.lower()
            name = PurePosixPath(lower)
            if (name.suffix not in EXTENSIONS or int(size) > 1024 * 1024
                    or SKIP_DIRS.intersection(name.parts) or "assets/plugins/" in lower
                    or lower.endswith((".min.js", ".g.cs", ".designer.cs", ".generated.cs", ".d.ts"))):
                continue
            reader.stdin.write(oid + b"\n")
            reader.stdin.flush()
            _, kind, length = reader.stdout.readline().split()
            data = reader.stdout.read(int(length))
            if kind != b"blob" or reader.stdout.read(1) != b"\n":
                raise RuntimeError(f"Failed to read {path}")
            if b"\0" in data or re.search(rb"auto[- ]?generated|code generated .*do not edit", data[:512], re.I):
                continue
            yield path, data.splitlines()


def blocks(lines):
    code = [(i, line.strip()) for i, line in enumerate(lines, 1)
            if re.search(rb"\w", line) and not line.lstrip().startswith(
                (b"//", b"#", b"/*", b"*", b"import ", b"using ", b"namespace ", b"package "))]
    for i in range(len(code) - WINDOW + 1):
        block = tuple(line for _, line in code[i:i + WINDOW])
        if len(set(block)) >= 4:
            yield code[i][0], block


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD", help="Git commit or branch to inspect")
    parser.add_argument("paths", nargs="*", help="optional Git paths relative to the repository root")
    args = parser.parse_args()
    if git("rev-parse", "--show-prefix").strip():
        parser.error("Run from the repository root")
    revision = git("rev-parse", "--verify", "--end-of-options", args.ref + "^{commit}").decode().strip()
    history = git("log", "-100", "--no-merges", "--no-renames", "--format=", "--name-only",
                  "-z", revision, "--", *args.paths)
    changes = Counter(os.fsdecode(p) for p in history.split(b"\0") if p)
    sizes, first, examples = {}, {}, {}
    hits = Counter()
    for path, lines in sources(revision, args.paths):
        sizes[path] = len(lines)
        for number, block in blocks(lines):
            other, start = first.setdefault(block, (path, number))
            if other == path and number - start < WINDOW:
                continue
            pair = other, path
            hits[pair] += 1
            examples.setdefault(pair, f"{other}:{start}  {path}:{number}")

    print(f"Scanned {len(sizes)} source files at {revision[:12]}")
    print("Repeated sequences (one example per file pair, ranked by matching windows)")
    for pair, _ in hits.most_common(12):
        print(examples[pair])
    print("Recent activity (commits touching path among last 100 non-merge commits in scope, lines)")
    for path in sorted(sizes, key=lambda p: (changes[p], sizes[p]), reverse=True)[:12]:
        print(f"{changes[path]:3}  {sizes[path]:5}  {path}")


if __name__ == "__main__":
    main()
