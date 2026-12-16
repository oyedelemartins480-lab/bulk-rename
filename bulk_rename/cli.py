"""Command line entry point."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import core
from .template import TemplateError, render


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bulk-rename", description="Rename many files at once.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--match", default="*", metavar="GLOB", help="which files, for example '*.jpg'")
    how = ap.add_mutually_exclusive_group(required=True)
    how.add_argument("--to", metavar="TEMPLATE", help="for example 'trip-{n:3}'")
    how.add_argument("--replace", nargs=2, metavar=("OLD", "NEW"), help="swap text in the name")
    how.add_argument("--regex", nargs=2, metavar=("PATTERN", "NEW"), help=r"regex swap; \1 works in NEW")
    how.add_argument("--undo", action="store_true")
    ap.add_argument("--start", type=int, default=1, help="first value of {n}")
    ap.add_argument("--go", action="store_true", help="actually rename")
    a = ap.parse_args(argv)

    try:
        if not a.folder.is_dir():
            raise core.RenameError(f"{a.folder} is not a folder")
        if a.undo:
            print(f"Restored {core.undo(a.folder)} name(s).")
            return 0

        files = sorted((p for p in a.folder.glob(a.match) if p.is_file() and not p.name.startswith(".")),
                       key=core.natural_key)
        plan = []
        for i, path in enumerate(files, a.start):
            if a.to:
                new = render(a.to, path, i)
            elif a.replace:
                new = path.stem.replace(*a.replace) + path.suffix
            else:
                new = re.sub(a.regex[0], a.regex[1], path.stem) + path.suffix
            if new != path.name:
                plan.append((path, path.with_name(new)))

        if not plan:
            print("No names would change.")
            return 0
        core.check(plan)
        width = max(len(s.name) for s, _ in plan)
        for s, d in plan:
            print(f"{s.name:<{width}}  ->  {d.name}")
        if a.go:
            core.apply(plan, a.folder)
            print(f"\nRenamed {len(plan)} file(s). Undo with --undo.")
        else:
            print(f"\nPreview only. Add --go to rename {len(plan)} file(s).")
    except (core.RenameError, TemplateError, re.error) as err:
        print(f"Nothing was renamed.\n{err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
