"""Mathematics on the crypto pages: written in LaTeX, rendered by KaTeX when build.py runs, served as HTML+MathML.

A page's text marks inline mathematics as $...$ and display mathematics as $$...$$, in body text outside
<code>, <pre>, <svg>, <script> and <style>. typeset() replaces each with KaTeX's HTML+MathML, adds KaTeX's
stylesheet to the head (the copy in crypto-kit/katex/, served with the site; no CDN), and refuses a page whose text
still writes mathematics in plain characters (carets, Unicode superscripts, "mod", Greek letters).

The renderings are stored beside the page in math.json, so building or checking a page needs only Python.
A formula not yet in math.json is rendered by .github/pages/katex/render.mjs with the pinned katex package
(install once: npm ci --prefix .github/pages/katex). With --check, a missing formula is an error; the pages
workflow also re-renders every stored formula with render.mjs --check, so math.json is KaTeX's own output.

Standard library only.
"""
import html
import json
import os
import re
import subprocess
import sys

KATEX = "0.19.1"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
RENDER = os.path.join(ROOT, ".github", "pages", "katex", "render.mjs")
# KaTeX's stylesheet and woff2 fonts, written into the repository by render.mjs --vendor and checked by the workflow.
VENDOR_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "katex", "katex.min.css")
# KaTeX's glyphs run larger than the body face at the same size; 1.08em matches its x-height to the text.
# Display equations are centered with room above and below, and scroll sideways on a narrow screen.
MATH_CSS = (".katex { font-size: 1.08em; text-rendering: auto; }\n"
            ".katex-display { margin: 1.1em 0 1.3em; padding: .35em 0; overflow-x: auto; overflow-y: hidden; }\n"
            ".katex-display > .katex { font-size: 1.12em; }\n"
            "td .katex, th .katex { font-size: 1em; }\n"
            ".math-nb { white-space: nowrap; }\n")

# Regions whose text is never mathematics to typeset: code, figures, scripts, comments, and every tag itself.
SKIP = re.compile(r"<(script|style|svg|code|pre|textarea|title)\b.*?</\1>|<!--.*?-->|<[^>]*>", re.S)
MATH = re.compile(r"\$\$(.+?)\$\$|\$([^$]+?)\$", re.S)
MATH_P = re.compile(MATH.pattern + r"([.,;:!?)\]\u2019\u201d]+)?", re.S)
# Plain-character mathematics left in body text. Each pattern names what it catches.
ASCII = [
    (re.compile(r"\^"), "a caret exponent"),
    (re.compile(r"exp\(|sqrt\(|√"), "a root or exp written in characters"),
    (re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ᵃᵇᵉᵏᵐⁿˣʸ₀₁₂₃₄₅₆₇₈₉]"), "a Unicode superscript or subscript"),
    (re.compile(r"(?<![“\"])\bmod\b(?![”\"])"), "mod outside mathematics"),
    (re.compile(r"\bO\("), "big-O outside mathematics"),
    (re.compile(r"[λπ℘⟨⟩‖≠±≈≤≥↦]"), "a mathematical symbol outside mathematics"),
    (re.compile(r"(?<![\w&#;/-])[A-Za-z]′?\s=\s"), "a variable assignment outside mathematics"),
    (re.compile(r"\w·\w"), "a product written with a middle dot"),
]
TAGS = re.compile(r"<su[pb]\b")


def _zones(body):
    """Yield (is_text, chunk) over the body: text runs where mathematics may sit, and everything else."""
    pos = 0
    for m in SKIP.finditer(body):
        if m.start() > pos:
            yield True, body[pos:m.start()]
        yield False, m.group(0)
        pos = m.end()
    if pos < len(body):
        yield True, body[pos:]


def _tex(raw):
    tex = html.unescape(raw).strip()
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "{,}", tex)     # 15,625 keeps its comma tight


def _render(items):
    if not os.path.exists(os.path.join(os.path.dirname(RENDER), "node_modules", "katex")):
        raise SystemExit("KaTeX is not installed: run npm ci --prefix .github/pages/katex, then build.py again")
    run = subprocess.run(["node", RENDER], input=json.dumps(items), capture_output=True, text=True)
    if run.returncode:
        why = [l for l in run.stderr.splitlines() if "ParseError:" in l] or run.stderr.strip().splitlines()[-1:]
        raise SystemExit(f"KaTeX refused a formula: {why[0].strip()}")
    out = json.loads(run.stdout)
    if out["katex"] != KATEX:
        raise SystemExit(f"installed KaTeX is {out['katex']}, the pages pin {KATEX}: run npm ci --prefix .github/pages/katex")
    return out["html"]


def check_plain(body, where):
    """Fail when body text outside mathematics, code and figures still writes a formula in plain characters."""
    bad = []
    for is_text, chunk in _zones(body):
        if not is_text:
            if TAGS.match(chunk):
                bad.append(("a <sup> or <sub> tag", chunk))
            continue
        text = MATH.sub(" ", chunk)
        if "$" in text:
            bad.append(("an unmatched $", html.unescape(text[max(0, text.index("$") - 30):text.index("$") + 30])))
        for rx, what in ASCII:
            for m in rx.finditer(text):
                bad.append((what, html.unescape(text[max(0, m.start() - 30):m.end() + 30]).replace("\n", " ")))
    if bad:
        lines = "\n".join(f"  {what}: …{ctx}…" for what, ctx in bad[:40])
        raise SystemExit(f"{where}: {len(bad)} formula(s) still in plain characters; write them as $...$ LaTeX:\n{lines}")


def typeset(page, path):
    """Return page with every $...$ and $$...$$ in its body rendered by KaTeX; keep math.json beside path current."""
    head, sep, body = page.partition("<body")
    if not sep:
        return page
    where = os.path.relpath(path, ROOT)
    found = []
    for is_text, chunk in _zones(body):
        if is_text:
            for m in MATH.finditer(chunk):
                found.append((_tex(m.group(1) if m.group(1) is not None else m.group(2)), m.group(1) is not None))
    check_plain(body, where)
    store_path = os.path.join(os.path.dirname(path), "math.json")
    stored = {}
    if os.path.exists(store_path):
        with open(store_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if data.get("katex") == KATEX:
            stored = {(f["tex"], f["display"]): f["html"] for f in data["formulas"]}
    wanted = sorted(set(found), key=lambda k: (k[1], k[0]))
    missing = [k for k in wanted if k not in stored]
    checking = "--check" in sys.argv
    if missing and checking:
        raise SystemExit(f"{where}: {len(missing)} formula(s) not rendered in math.json, e.g. {missing[0][0]!r}: "
                         "run its build.py and commit the result")
    if missing:
        for k, h in zip(missing, _render([{"tex": t, "display": d} for t, d in missing])):
            stored[k] = h
    store = {"katex": KATEX, "formulas": [{"tex": t, "display": d, "html": stored[(t, d)]} for t, d in wanted]}
    text = "{\n" + f'"katex": "{KATEX}",\n"formulas": [\n' + ",\n".join(
        json.dumps(f, ensure_ascii=False) for f in store["formulas"]) + "\n]\n}\n"
    if checking:
        with open(store_path, encoding="utf-8") as fh:
            if fh.read() != text:
                raise SystemExit(f"{os.path.relpath(store_path, ROOT)} is not current: run its build.py and commit the result")
    else:
        with open(store_path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def sub(chunk):
        # A short inline formula never breaks across lines, and punctuation right after it stays on its line.
        def one(m):
            key = (_tex(m.group(1) if m.group(1) is not None else m.group(2)), m.group(1) is not None)
            if key[1] or len(key[0]) > 40:
                return stored[key] + (m.group(3) or "")
            return f'<span class="math-nb">{stored[key]}{m.group(3) or ""}</span>'
        return MATH_P.sub(one, chunk)
    body = "".join(sub(c) if t else c for t, c in _zones(body))
    if wanted:
        href = os.path.relpath(VENDOR_CSS, os.path.dirname(os.path.abspath(path))).replace(os.sep, "/")
        head = head.replace("</head>", f'<link rel="stylesheet" href="{href}">\n<style>{MATH_CSS}</style>\n</head>', 1)
    return head + sep + body
