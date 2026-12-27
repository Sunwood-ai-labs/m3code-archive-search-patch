"""Round-trip both variants in disposable copies of the actual upstream files."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = "b04a1049af3a1d33ac37f7da6d01d90894575278"
source = Path(sys.argv[1]).resolve()


def run(*args, cwd, ok=True):
    result = subprocess.run(args, cwd=cwd, capture_output=True, timeout=30)
    if (result.returncode == 0) != ok:
        raise RuntimeError((args, result.stdout, result.stderr))
    return result.stdout


def exercise(native):
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "test checkout"
        run("git", "clone", "--quiet", "--shared", "--no-checkout", source, target, cwd=tmp)
        names = ["archive-search.patch"] + (["native.patch"] if native else [])
        paths = [line.split()[2][2:] for name in names
                 for line in (ROOT / "patches" / name).read_text().splitlines()
                 if line.startswith("diff --git ")]
        files = run("git", "ls-tree", "-r", "--name-only", BASE, "--", *paths,
                    cwd=target).decode().splitlines()
        run("git", "read-tree", BASE, cwd=target)
        run("git", "checkout-index", ".gitattributes", *files, cwd=target)

        def cli(action, ok=True):
            return run(sys.executable, ROOT / "patch.py", action, target,
                       *(["--mobile"] if native else []), cwd=tmp, ok=ok)

        def snapshot():
            return {p: (target / p).read_bytes() for p in paths if (target / p).exists()}

        before = snapshot()
        cli("check")
        assert snapshot() == before
        cli("revert", False)
        sample = target / files[0]
        sample.write_bytes(before[files[0]] + b"// local edit\n")
        dirty = snapshot()
        cli("apply", False)
        assert snapshot() == dirty
        run("git", "add", "--", files[0], cwd=target)
        sample.write_bytes(before[files[0]])
        cli("apply", False)
        assert snapshot() == before
        run("git", "restore", "--staged", "--", files[0], cwd=target)
        cli("apply")
        after = snapshot()
        assert all(before.get(p) != after.get(p) for p in paths)
        cli("apply", False)
        assert snapshot() == after
        if native:
            run(sys.executable, ROOT / "patch.py", "revert", target, cwd=tmp, ok=False)
            assert snapshot() == after
        sample.write_bytes(after[files[0]] + b"// later edit\n")
        cli("revert", False)
        assert sample.read_bytes().endswith(b"// later edit\n")
        sample.write_bytes(after[files[0]])
        cli("revert")
        assert snapshot() == before
        run("git", "diff", "--cached", "--exit-code", BASE, "--", *paths, cwd=target)
        print(f"{len(paths)} paths: check, conflict protection, apply and exact restore passed")


assert run("git", "rev-parse", "HEAD", cwd=source).decode().strip() == BASE
exercise(False)
exercise(True)
