"""Every hand-built page is served as itself.

For each index.html under docs/goat/, the built site must serve that file at the
same path, with the same <title>. A generated listing page written over it (the
hook's page for a directory with no README.md) fails this check.

Usage: python3 -I .github/pages/check-hand-pages.py site
"""

from __future__ import annotations

import pathlib
import re
import sys

TITLE = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)


def title(path: pathlib.Path) -> str:
    match = TITLE.search(path.read_text(encoding="utf-8", errors="replace"))
    return " ".join(match.group(1).split()) if match else ""


def main(site: str) -> int:
    docs, out = pathlib.Path("docs"), pathlib.Path(site)
    bad, n = [], 0
    for src in sorted((docs / "goat").rglob("index.html")):
        rel = src.relative_to(docs)
        built = out / rel
        n += 1
        if not built.is_file():
            bad.append(f"{rel}: not in the built site")
        elif title(built) != title(src):
            bad.append(f"{rel}: served with title {title(built)!r}, its own is {title(src)!r}")
    for line in bad:
        print(f"check-hand-pages: {line}")
    if bad:
        return 1
    print(f"check-hand-pages: {n} hand-built pages under docs/goat serve as themselves")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "site"))
