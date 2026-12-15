"""No link in running text is a whole sentence.

A link in a paragraph, list item or definition is labelled in a few words: the
name of what it opens, or a short call to action ("Every connection, one by
one"), styled by the design system's a.cta rule (docs/design-system/sitebar.css;
README.md, LINKS). This check reads every hand-built page, each index.html under docs/goat/
and docs/hello-galaxy/, and fails on any link in running text whose words number
more than MAX_WORDS.

Not running text, so not counted:
  - a link that is a card, button or figure: it has a class in BUTTONS, or it
    holds an image, a drawing or a heading-and-description pair (an a.cta link
    is running text and is counted);
  - a link inside <nav>, a table, a <figure>, or a list of links (ul.gl-links,
    the related-explainer cards in aside.sitebar-related, the notes pages'
    evidence lists, each item a label for what it opens);
  - a link marked data-title: its text is the title of the work it cites.

Usage: python3 -I .github/pages/check-link-text.py
"""

from __future__ import annotations

import html.parser
import pathlib
import sys

MAX_WORDS = 8
PROSE = {"p", "li", "dd", "dt"}            # running text; a table cell is a listing
SKIP_INSIDE = {"nav", "table", "figure", "svg", "script", "style", "summary", "title"}
SKIP_LISTS = {"gl-links", "sitebar-related"}
BUTTONS = {"btn", "button", "card"}
BLOCKY = {"img", "picture", "svg", "div", "h2", "h3", "h4"}
BREAKS = {"br"}                             # a line break inside a link separates words
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Links(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, dict]] = []
        self.link: dict | None = None
        self.found: list[tuple[int, str]] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.link is not None and tag in BLOCKY:
            self.link["blocky"] = True
        if self.link is not None and tag in BREAKS:
            self.link["text"].append(" ")
        if tag == "a" and self.link is None:
            self.link = {"attrs": a, "text": [], "line": self.getpos()[0], "blocky": False,
                         "ctx": [(t, at) for t, at in self.stack]}
        if tag not in VOID:
            self.stack.append((tag, a))

    def handle_startendtag(self, tag, attrs):
        if self.link is not None and tag in BLOCKY:
            self.link["blocky"] = True
        if self.link is not None and tag in BREAKS:
            self.link["text"].append(" ")

    def handle_endtag(self, tag):
        if tag == "a" and self.link is not None:
            self.check(self.link)
            self.link = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.link is not None:
            self.link["text"].append(data)

    def check(self, link: dict) -> None:
        attrs, ctx = link["attrs"], link["ctx"]
        if set((attrs.get("class") or "").split()) & BUTTONS or "data-title" in attrs or link["blocky"]:
            return
        tags = [t for t, _ in ctx]
        if any(t in SKIP_INSIDE for t in tags):
            return
        if any(set((at.get("class") or "").split()) & SKIP_LISTS for _, at in ctx):
            return
        if not any(t in PROSE for t in tags):
            return
        # Fragments split by inline markup (<code>, <wbr>) join as written: the
        # page's own whitespace separates words, and <br> adds a space above.
        words = "".join(link["text"]).split()
        if len(words) > MAX_WORDS:
            self.found.append((link["line"], " ".join(words)))


def pages(docs: pathlib.Path) -> list[pathlib.Path]:
    return sorted([*(docs / "goat").rglob("index.html"), *(docs / "hello-galaxy").rglob("index.html")])


def main() -> int:
    docs = pathlib.Path("docs")
    bad, n = [], 0
    for page in pages(docs):
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        n += 1
        for line, text in parser.found:
            bad.append(f"{page}:{line}: a link of {len(text.split())} words: {text!r}")
    for line in bad:
        print(f"check-link-text: {line}")
    if bad:
        print(f"check-link-text: label each link in {MAX_WORDS} words or fewer: keep the sentence as text and "
              f"end it with a short <a class=\"cta\"> (docs/design-system/sitebar.css; README.md, LINKS), or link the name "
              f"of the thing only; a cited work's own title takes data-title")
        return 1
    print(f"check-link-text: {n} hand-built pages, no link in running text over {MAX_WORDS} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
