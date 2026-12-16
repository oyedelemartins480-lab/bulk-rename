"""Plan, check and apply renames."""
from __future__ import annotations

import json
import os
import re
import uuid
from pathlib import Path

LOG_NAME = ".bulk-rename.json"
_ILLEGAL = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


class RenameError(Exception):
    """One or more problems; nothing has been renamed."""


def natural_key(path: Path) -> list:
    """Sort page2 before page10."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", path.name)]


def check(plan: list[tuple[Path, Path]]) -> None:
    """Raise if the plan would lose a file. Runs before anything is touched."""
    problems, targets, sources = [], {}, {src for src, _ in plan}
    for src, dst in plan:
        if not dst.name or dst.name in (".", "..") or _ILLEGAL.search(dst.name):
            problems.append(f"{src.name}: '{dst.name}' is not a safe file name")
        if dst in targets:
            problems.append(f"{src.name} and {targets[dst].name} would both become {dst.name}")
        elif dst.exists() and dst not in sources and not os.path.samefile(src, dst):
            problems.append(f"{src.name}: {dst.name} already exists")
        targets[dst] = src
    if problems:
        raise RenameError("\n".join(problems))


def apply(plan: list[tuple[Path, Path]], log_dir: Path | None = None) -> None:
    """Rename in two steps, so a->b and b->a in one run works."""
    check(plan)
    parked = []
    try:
        for src, dst in plan:
            temp = src.with_name(f".{uuid.uuid4().hex}.tmp")
            src.rename(temp)
            parked.append((temp, src, dst))
        for temp, _, dst in parked:
            temp.rename(dst)
    except OSError:
        for temp, src, dst in parked:
            current = temp if temp.exists() else dst
            current.rename(src)
        raise
    if log_dir:
        record = [[str(s.resolve()), str(d.resolve())] for s, d in plan]
        (log_dir / LOG_NAME).write_text(json.dumps(record, indent=1), encoding="utf-8")


def undo(log_dir: Path) -> int:
    log = log_dir / LOG_NAME
    if not log.exists():
        raise RenameError("nothing to undo in this folder")
    plan = [(Path(d), Path(s)) for s, d in json.loads(log.read_text(encoding="utf-8"))]
    missing = [d.name for d, _ in plan if not d.exists()]
    if missing:
        raise RenameError("these files have moved since: " + ", ".join(missing))
    apply(plan)
    log.unlink()
    return len(plan)
