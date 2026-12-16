<p align="center"><img src="assets/banner.svg" alt="bulk-rename" width="100%"></p>

[![CI](https://github.com/oyedelemartins480-lab/bulk-rename/actions/workflows/ci.yml/badge.svg)](https://github.com/oyedelemartins480-lab/bulk-rename/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/Python%203.10%2B-5eead4?style=flat&labelColor=0e131b) ![zero dependencies](https://img.shields.io/badge/zero%20dependencies-5eead4?style=flat&labelColor=0e131b) [![MIT](https://img.shields.io/badge/licence-MIT-8b98a9?style=flat)](LICENSE)

Forty screenshots called `Screenshot 2026-12-01 at 09.14.22.png`. Scanned pages where `page10` sorts before `page2`. `bulk-rename` fixes the lot in one command and shows you every new name first.

```console
$ bulk-rename scans --to "csc201-{n:2}"
page1.jpg   ->  csc201-01.jpg
page2.jpg   ->  csc201-02.jpg
page10.jpg  ->  csc201-03.jpg
page11.jpg  ->  csc201-04.jpg

Preview only. Add --go to rename 4 file(s).
```

`page10` landed in third place, where it belongs. Add `--go` to do it, and `--undo` if you regret it.

```console
$ bulk-rename scans --to "csc201-{n:2}" --go | tail -1
Renamed 4 file(s). Undo with --undo.

$ bulk-rename scans --undo
Restored 4 name(s).
```

## Install

```bash
pip install git+https://github.com/oyedelemartins480-lab/bulk-rename
```

## Three ways to rename

```bash
bulk-rename photos --to "lagos-{date}-{n:3}"           # build a new name
bulk-rename photos --replace "Screenshot " "shot-"     # swap some text
bulk-rename photos --regex "IMG_0*(\d+)" "photo-\1"    # swap with a regex
```

Add `--match "*.jpg"` to any of them to pick files.

### Template fields

| Field | Gives you |
| --- | --- |
| `{n}`, `{n:3}` | Counter, optionally zero-padded: `7`, `007` |
| `{name}` | The original name |
| `{slug}` | The original name, lowercase with dashes |
| `{date}`, `{date:%d-%m-%Y}` | Date the file was last modified |
| `{parent}` | Name of the folder it is in |
| `{ext}` | The extension. Added for you unless you place it yourself |

## It would rather stop than lose a file

The whole plan is checked before the first rename. If two files would get the same name, nothing happens:

```console
$ bulk-rename scans --to "page" --go
Nothing was renamed.
page2.jpg and page1.jpg would both become page.jpg
page10.jpg and page2.jpg would both become page.jpg
page11.jpg and page10.jpg would both become page.jpg
```

It also refuses to replace a file that isn't part of the plan, and rejects names that would break on Windows.

**Swaps work.** Renaming `a` to `b` while `b` becomes `a` destroys a file if done one at a time. Every file is first parked under a temporary name, then moved to its final one. If the system fails halfway, the originals are put back.

## Licence

MIT. See [LICENSE](LICENSE).

---

Built by [Martins Oyedele](https://wmars.live) in Lagos, Nigeria.
