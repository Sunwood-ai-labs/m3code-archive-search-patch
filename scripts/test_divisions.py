"""Exercise the pinned default Divisions overlay in the CI checkout."""
from pathlib import Path
import hashlib
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
target, divisions = (Path(arg).resolve() for arg in sys.argv[1:])
index = target / ".git/index"


def run(*args, success=True):
    before = index.read_bytes()
    result = subprocess.run([sys.executable, *args], timeout=45, capture_output=True)
    assert index.read_bytes() == before
    assert (result.returncode == 0) == success, result.stderr
    return result


def snapshot():
    return {
        path.relative_to(target): (path.stat().st_mode, hashlib.sha256(path.read_bytes()).digest())
        for path in target.rglob("*")
        if ".git" not in path.relative_to(target).parts and path.is_file()
    }


def reject():
    before = snapshot()
    run(root / "patch.py", "apply", target, success=False)
    assert snapshot() == before


base = snapshot()
run(divisions, "apply", target)
overlay = snapshot()
for native in ((), ("--mobile",)):
    run(root / "patch.py", "check", target, *native)
    assert snapshot() == overlay
    run(root / "patch.py", "apply", target, *native)
    after = snapshot()
    run(root / "patch.py", "apply", target, *native, success=False)
    assert snapshot() == after
    run(root / "patch.py", "revert", target, *native)
    assert snapshot() == overlay
for rel in ("Sidebar.tsx", "sidebar/SidebarThreadRow.tsx"):
    path = target / "apps/web/src/components" / rel
    original = path.read_bytes()
    path.write_bytes(original + b"\n")
    reject()
    path.write_bytes(subprocess.check_output(
        ["git", "show", "HEAD:" + path.relative_to(target).as_posix()], cwd=target, timeout=15
    ))
    reject()
    path.write_bytes(original)
run(divisions, "apply", target, "--only", "blue")
reject()
run(divisions, "restore", target)
assert snapshot() == base
