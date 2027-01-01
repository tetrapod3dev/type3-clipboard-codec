"""Prepare typeedit-ctl commands for a fresh before.vnd/trial.vnd pair. Never start TypeEdit."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prepare(trial: Path) -> dict[str, object]:
    """Copy a checked trial to its unique controller name and return argv and SHA-256.

    The source pair under local/diagnostics is preserved. I/O and validation
    errors propagate. Reusing a prepared folder fails instead of overwriting it.
    """
    base = ROOT / "local" / "diagnostics"
    trial = trial.absolute()
    folder = trial.parent
    match = re.fullmatch(r"lab-([a-z0-9_]{8})", folder.name)
    if not match or folder.parent != base or trial.name != "trial.vnd":
        raise ValueError("expected local/diagnostics/lab-xxxxxxxx/trial.vnd")
    before = folder / "before.vnd"
    for path in (before, trial):
        if path.resolve(strict=True) != path or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("expected independent local files")
    target = folder / f"trial-{match[1]}.vnd"
    if target.with_suffix(".requested").exists():
        raise ValueError("already requested; use typeedit-ctl instance list")
    data = trial.read_bytes()
    if not data or data != before.read_bytes():
        raise ValueError("expected an unchanged trial matching before.vnd")
    with target.open("xb") as out:
        out.write(data)
    return {
        "before": str(before),
        "trial": str(target),
        "digest": hashlib.sha256(data).hexdigest(),
        "controller": commands(target, ROOT, compare=(ROOT / "research" / "typeedit_lab.py").is_file()),
    }


def commands(trial: Path, root: Path, *, compare: bool) -> dict[str, object]:
    """Build argv for one named trial without starting processes. Safe to repeat."""
    exe = root.parent / "typeedit-controller" / ".venv" / "Scripts" / "typeedit-ctl.exe"
    ctl = str(exe) if exe.is_file() else "typeedit-ctl"
    compare_argv = None
    if compare:
        before = trial.with_name("before.vnd")
        compare_argv = [sys.executable, "-m", "research.typeedit_lab", "compare", str(before), str(trial)]
    return {
        "env": {"TYPEEDIT_TRIAL_ROOT": str(trial.parent.parent)},
        "list": [ctl, "instance", "list"],
        "open_once": [ctl, "document", "open", str(trial)],
        "compare_after_save": compare_argv,
        "policy": (
            "List first. Open once only if verified and candidates is empty. "
            "Never retry open. Exit 3 requires review. Confirm the active document before editing."
        ),
    }


def main() -> int:
    """Prepare one trial offline. Return 0 for a new copy or 1 on failure. Never retry automatically."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path, help="local/diagnostics/lab-xxxxxxxx/trial.vnd")
    try:
        result = prepare(parser.parse_args().trial)
    except (OSError, ValueError) as exc:
        print(json.dumps({"version": 1, "error": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps({"version": 1, "result": result}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
