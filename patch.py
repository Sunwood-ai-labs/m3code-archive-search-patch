"""Apply or reverse the archive search source patch without changing the index."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

BASE = "b04a1049af3a1d33ac37f7da6d01d90894575278"
PATCHES = Path(__file__).resolve().parent / "patches"
ABSENT = "0" * 40


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "apply", "revert"])
    parser.add_argument("checkout", type=Path, help="root of the M3 Code Git checkout")
    parser.add_argument("--mobile", action="store_true", help="also patch native mobile")
    args = parser.parse_args()
    root = args.checkout.resolve()

    def git(*params, data=None):
        return subprocess.run(["git", *params], cwd=root, check=True, text=True,
                              input=data, stdout=subprocess.PIPE, timeout=30).stdout.strip()

    if Path(git("rev-parse", "--show-toplevel")).resolve() != root:
        sys.exit("Pass the checkout root, not a subdirectory.")
    if git("rev-parse", "HEAD") != BASE:
        sys.exit(f"Unsupported checkout. Expected {BASE}. Use a separate clone.")
    patches = [PATCHES / "archive-search.patch"]
    if args.mobile:
        patches.append(PATCHES / "native.patch")
    elif args.action == "revert" and (
        root / "apps/mobile/src/features/threads/useNavigationThreadSearch.ts"
    ).exists():
        sys.exit("Native search is present. Use revert with --mobile.")

    expected = {}
    for patch in patches:
        for diff in patch.read_text(encoding="utf-8").split("diff --git ")[1:]:
            match = re.match(r"a/([\w./-]+) b/\1\n(?:new file mode 100644\n)?"
                             r"index ([a-f0-9]{40})\.\.([a-f0-9]{40})", diff)
            if not match:
                sys.exit(f"Unexpected patch header in {patch.name}")
            path, old, new = match.groups()
            if not (root / path).resolve().is_relative_to(root) or path in expected:
                sys.exit(f"Invalid target: {path}")
            expected[path] = (old, new)

    def verify(side):
        present = [path for path in expected if (root / path).is_file()]
        hashes = git("hash-object", "--stdin-paths", data="".join(p + "\n" for p in present))
        actual = dict(zip(present, hashes.splitlines(), strict=True))
        for path, pair in expected.items():
            if actual.get(path, ABSENT) != pair[side] or (root / path).is_symlink():
                sys.exit(f"Unexpected contents: {path}. Check local edits and patch state.")

    if len(expected) != (22 if args.mobile else 13):
        sys.exit("Incomplete patch bundle.")
    reverse = args.action == "revert"
    git("diff", "--cached", "--quiet", "HEAD", "--", *expected)
    verify(int(reverse))
    options = ["--reverse"] if reverse else []
    git("apply", "--check", *options, *patches)
    if args.action != "check":
        git("apply", *options, *patches)
        verify(int(not reverse))
    print(f"{args.action} OK ({len(expected)} files, {BASE[:8]})")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError) as error:
        sys.exit(f"Patch stopped: {error}")
