"""The {name} template language used by --to."""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

_FIELD = re.compile(r"\{(\w+)(?::([^{}]*))?\}")


class TemplateError(ValueError):
    pass


def slug(text: str) -> str:
    return re.sub(r"[^\w]+", "-", text.lower()).strip("-_") or "file"


def render(template: str, path: Path, index: int) -> str:
    """Fill a template for one file. The extension is kept unless {ext} is used."""
    def fill(m: re.Match) -> str:
        field, arg = m.group(1), m.group(2)
        if field == "n":
            if arg and not arg.isdigit():
                raise TemplateError("{n:3} takes a number of digits")
            return str(index).zfill(int(arg or 0))
        if field == "name":
            return path.stem
        if field == "slug":
            return slug(path.stem)
        if field == "ext":
            return path.suffix.lstrip(".")
        if field == "parent":
            return path.resolve().parent.name
        if field == "date":
            return datetime.fromtimestamp(path.stat().st_mtime).strftime(arg or "%Y-%m-%d")
        raise TemplateError(f"unknown field {{{field}}}")

    result = _FIELD.sub(fill, template)
    return result if "{ext}" in template else result + path.suffix
