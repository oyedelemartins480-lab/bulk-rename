import os
from pathlib import Path

import pytest

from bulk_rename import core
from bulk_rename.cli import main
from bulk_rename.template import TemplateError, render


@pytest.fixture
def folder(tmp_path):
    for n in ("page10.txt", "page2.txt", "page1.txt"):
        (tmp_path / n).write_text(n)
    return tmp_path


def contents(d):
    return {p.name: p.read_text() for p in d.iterdir() if not p.name.startswith(".")}


def test_numbers_follow_natural_order(folder):
    assert main([str(folder), "--to", "ch-{n:2}", "--go"]) == 0
    assert contents(folder) == {"ch-01.txt": "page1.txt", "ch-02.txt": "page2.txt", "ch-03.txt": "page10.txt"}


def test_preview_and_undo(folder):
    before = contents(folder)
    main([str(folder), "--to", "x{n}"])
    assert contents(folder) == before
    main([str(folder), "--to", "x{n}", "--go"])
    assert contents(folder) != before
    assert main([str(folder), "--undo"]) == 0
    assert contents(folder) == before
    assert main([str(folder), "--undo"]) == 1


def test_swapping_names_does_not_lose_a_file(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.write_text("A"); b.write_text("B")
    core.apply([(a, b), (b, a)])
    assert (a.read_text(), b.read_text()) == ("B", "A")


def test_collision_stops_everything(folder, capsys):
    before = contents(folder)
    assert main([str(folder), "--to", "same", "--go"]) == 1
    assert contents(folder) == before
    assert "would both become same.txt" in capsys.readouterr().err


def test_will_not_overwrite_a_bystander(folder):
    (folder / "taken.md").write_text("keep")
    assert main([str(folder), "--match", "page1.txt", "--to", "taken.md{ext}", "--go"]) == 0
    (folder / "busy.txt").write_text("keep")
    assert main([str(folder), "--match", "page2.txt", "--to", "busy", "--go"]) == 1
    assert (folder / "busy.txt").read_text() == "keep"


def test_replace_and_regex_leave_the_extension_alone(tmp_path):
    (tmp_path / "my.txt.notes.txt").touch()
    main([str(tmp_path), "--replace", ".txt", "", "--go"])
    assert [p.name for p in tmp_path.glob("*.txt")] == ["my.notes.txt"]
    (tmp_path / "IMG_0042.jpg").touch()
    main([str(tmp_path), "--match", "*.jpg", "--regex", r"IMG_0*(\d+)", r"photo-\1", "--go"])
    assert (tmp_path / "photo-42.jpg").exists()


def test_template_fields(tmp_path):
    p = tmp_path / "CSC 201: Notes!.PDF"
    p.touch()
    os.utime(p, (1_750_000_000, 1_750_000_000))
    assert render("{date:%Y}-{slug}", p, 1) == "2025-csc-201-notes.PDF"
    assert render("{n:3}.{ext}", p, 7) == "007.PDF"
    with pytest.raises(TemplateError):
        render("{nope}", p, 1)


def test_unsafe_names_are_refused():
    with pytest.raises(core.RenameError, match="safe"):
        core.check([(Path("a"), Path("what?.txt"))])
