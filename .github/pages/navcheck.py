#!/usr/bin/env python3
"""Render every goat page with Playwright and fail when its navigation is broken.

  python .github/pages/navcheck.py <site-dir | base-url> [<page> ...]

<page> is a path such as goat/security/ (default: every page in docs/design-system/sitebar.py).
Each page is loaded at 360, 390, 768, 1024, 1280, 1440 and 1920 px wide, with its menus closed and
then with each menu open, and the check fails when:

  - there is more than one top bar (a strip above the site bar, a second sticky bar, the old sitenav), or any
    second horizontal bar: a row of three or more links side by side across the page near its top, or the old
    "On this page" row under the site bar;
  - the contents list in the margin overlaps the page's content, at the top, middle or end of the page;
  - a navigation label is cut: its scrollWidth exceeds its clientWidth, it runs outside the window or
    outside a box that clips it, or a row of links overflows and hides some of them;
  - a navigation label wraps to two lines;
  - two navigation items overlap;
  - a separator, or a stray character such as a dot, sits in the bar without an item on both sides;
  - the wordmark is not the mark plus the word goat;
  - the site bar's markup differs from the canonical one written by sitebar.py, or its items look different
    (type, weight, color, size) from one page to the next;
  - a part of the navigation runs past the window's right edge.

MkDocs pages (the home page and two documentation pages) are checked too: their theme header is their one
bar, and no second bar, no site bar and no sideways scroll may join it.

Chrome: Playwright's "chrome" channel (installed on GitHub's Ubuntu runners), else its own Chromium.
"""
import functools
import http.server
import os
import sys
import threading
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "docs", "design-system"))
import sitebar  # noqa: E402

WIDTHS = (360, 390, 768, 1024, 1280, 1440, 1920)

# Runs in the page. Returns a list of problems in the current state.
PROBE = r"""(arg) => {
  const mk = arg.startsWith('mk:'), state = arg.replace(/^mk:/, '');
  const bad = [];
  const vw = document.documentElement.clientWidth;
  const shown = e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect();
    return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0 && e.getClientRects().length > 0; };
  const label = e => (e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40) || e.tagName;
  const bars = [...document.querySelectorAll('header.sitebar, header.sitenav, .sitenav, nav.goat-tree, header.md-header, .md-tabs, body > header, body > nav')]
    .filter(e => !e.matches('.sitebar-pager, .sitebar-toc') && (e.matches('.sitebar, .sitenav, .goat-tree, .md-header, .md-tabs') || e.getBoundingClientRect().height < 160)).filter((e, i, a) => a.indexOf(e) === i && shown(e) && !a.some(o => o !== e && o.contains(e)));
  // on an MkDocs page its theme header is counted as its bar; the theme's own controls are not ours to measure
  const own = mk ? bars.filter(b => !b.matches('.md-header, .md-tabs')) : bars;
  window.scrollTo(0, 0);
  const tops = bars.filter(e => e.getBoundingClientRect().top < 140);
  if (mk) { if (!document.querySelector('header.md-header')) bad.push('no MkDocs header'); if (document.querySelector('header.sitebar')) bad.push('the site bar and the MkDocs header on one page'); }
  else if (!document.querySelector('header.sitebar')) bad.push('no site bar (header.sitebar)');
  for (const e of document.querySelectorAll('header.sitebar *, .sitebar-toc, .sitebar-toc *, .sitebar-pager, .sitebar-pager *'))
    if (shown(e) && getComputedStyle(e).position !== 'fixed' && e.getBoundingClientRect().right > vw + 1) {
      if (!e.closest('header.sitebar') || e.getBoundingClientRect().left < vw) { bad.push(`the navigation runs past the window's right edge (${e.tagName.toLowerCase()}.${e.className.baseVal ?? e.className})`); break; } }
  if (document.querySelector('.sitebar__page')) bad.push('a second horizontal bar: the "On this page" row under the site bar');
  // a second horizontal bar: three or more links (not tabs or buttons) side by side, near the top, outside the site bar and outside an open menu
  for (const box of document.querySelectorAll('body *')) {
    if (box.closest('header.sitebar, .sitebar-toc, [aria-hidden=true]') || !shown(box)) continue;
    const kids = [...box.children].filter(c => shown(c) && (c.matches('a[href]') || (c.children.length === 1 && c.firstElementChild.matches('a[href]'))));
    if (kids.length < 3) continue;
    const rs = kids.map(c => c.getBoundingClientRect()), r = box.getBoundingClientRect();
    const oneRow = rs.every(x => Math.abs(x.top - rs[0].top) < 4);
    if (oneRow && r.top + window.scrollY < 220 && (rs[rs.length - 1].right - rs[0].left) > vw * 0.4 && r.height < 80)
      bad.push(`a second horizontal bar: ${kids.length} links in a row (${box.tagName.toLowerCase()}.${[...box.classList].join('.')})`);
  }
  if (tops.length > 1) bad.push(`${tops.length} top bars: ${tops.map(e => e.tagName.toLowerCase() + '.' + [...e.classList].join('.')).join(', ')}`);
  for (const e of document.querySelectorAll('body *')) {
    const s = getComputedStyle(e);
    if ((s.position === 'sticky' || s.position === 'fixed') && shown(e) && !e.closest('header.sitebar, header.md-header') && !e.matches('header.sitebar, header.md-header')) {
      const r = e.getBoundingClientRect();
      if (r.top <= 1 && r.width > vw * 0.5 && r.height < 160) bad.push(`a second bar stuck to the top: ${e.tagName.toLowerCase()}.${[...e.classList].join('.')}`);
    }
  }
  // every label in every bar, and in every open menu
  const items = [];
  const onTop = e => { const r = e.getBoundingClientRect(); const x = Math.min(Math.max(r.left + r.width / 2, 0), vw - 1), y = r.top + r.height / 2;
    if (y < 0 || y >= window.innerHeight) return true; const t = document.elementFromPoint(x, y); return !t || e.contains(t) || t.contains(e); };
  for (const b of [...own, ...document.querySelectorAll('.sitebar-toc')]) for (const e of b.querySelectorAll('a, button')) if (shown(e) && onTop(e)) items.push(e);
  // the contents list in the margin never covers the page's content
  const toc = document.querySelector('.sitebar-toc');
  if (toc && shown(toc) && !toc.hasAttribute('data-open')) {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    for (const f of [0, 0.33, 0.66, 1]) {
      window.scrollTo(0, Math.round(max * f));
      const t = toc.getBoundingClientRect();
      for (const e of document.querySelectorAll('body *')) {
        if (e.closest('header.sitebar, .sitebar-toc, [aria-hidden=true], script, style, noscript') || e.contains(toc)) continue;
        if (!['P','H1','H2','H3','H4','LI','FIGURE','PRE','TABLE','IMG','svg','A','BUTTON','DT','DD','BLOCKQUOTE','CODE','INPUT','LABEL'].includes(e.tagName)) continue;
        const x = e.getBoundingClientRect();
        if (!x.width || !x.height || getComputedStyle(e).visibility === 'hidden') continue;
        if (Math.min(x.right, t.right) - Math.max(x.left, t.left) > 1 && Math.min(x.bottom, t.bottom) - Math.max(x.top, t.top) > 1) {
          bad.push(`the contents list overlaps ${e.tagName.toLowerCase()} "${(e.textContent || '').trim().slice(0, 30)}" at ${Math.round(f * 100)}% of the page`); break; }
      }
    }
    window.scrollTo(0, 0);
  }
  for (const e of items) {
    const name = label(e), r = e.getBoundingClientRect();
    if (e.scrollWidth > e.clientWidth + 1) bad.push(`"${name}" is cut (scrollWidth ${e.scrollWidth} > clientWidth ${e.clientWidth})`);
    if (r.left < -0.5 || r.right > vw + 0.5) bad.push(`"${name}" runs outside the window (${Math.round(r.left)}..${Math.round(r.right)} of ${vw})`);
    for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (s.overflowX !== 'visible' || s.overflowY !== 'visible' || (s.maskImage && s.maskImage !== 'none') || (s.webkitMaskImage && s.webkitMaskImage !== 'none')) {
        const q = p.getBoundingClientRect();
        if (r.left < q.left - 0.5 || r.right > q.right + 0.5) { bad.push(`"${name}" is cut by its row (${p.tagName.toLowerCase()}.${[...p.classList].join('.')})`); break; }
        if (s.maskImage && s.maskImage !== 'none' && p.scrollWidth > p.clientWidth + 1) { bad.push(`"${name}" sits in a row that fades out hidden links`); break; }
      }
    }
    // a label wraps when one of its words-runs (a text node) lays out on more than one line
    const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    for (let t = tw.nextNode(); t; t = tw.nextNode()) {
      if (!t.textContent.trim()) continue;
      const range = document.createRange(); range.selectNodeContents(t);
      const rs = [...range.getClientRects()].filter(x => x.width > 0.5).sort((a, c) => a.top - c.top);
      let n = rs.length ? 1 : 0;
      for (let k = 1; k < rs.length; k++) if (rs[k].top >= rs[k - 1].bottom - 1) n++;
      if (n > 1) { bad.push(`"${name}" wraps to ${n} lines`); break; }
    }
  }
  for (const b of own) for (const s of b.querySelectorAll('*')) {
    if (!shown(s)) continue;
    const st = getComputedStyle(s);
    if (st.overflowX === 'auto' || st.overflowX === 'scroll' || st.overflowX === 'hidden')
      if (s.scrollWidth > s.clientWidth + 1 && s.querySelector('a, button')) bad.push(`a row of links overflows and hides some (${s.tagName.toLowerCase()}.${[...s.classList].join('.')})`);
  }
  // overlap: the items of the bar rows with menus closed, and the items of each open menu among themselves
  const groups = new Map();
  for (const e of items) { const menu = e.closest('.sitebar__menu, .sitebar__pagelinks[id], ul[id]'); const k = menu && getComputedStyle(menu).position === 'absolute' ? menu : 'row';
    if (!groups.has(k)) groups.set(k, []); groups.get(k).push(e); }
  for (const [, g] of groups) for (let i = 0; i < g.length; i++) for (let j = i + 1; j < g.length; j++) {
    if (g[i].contains(g[j]) || g[j].contains(g[i])) continue;
    const a = g[i].getBoundingClientRect(), c = g[j].getBoundingClientRect();
    const w = Math.min(a.right, c.right) - Math.max(a.left, c.left), h = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
    if (w > 1 && h > 1) bad.push(`"${label(g[i])}" overlaps "${label(g[j])}"`);
  }
  // separators and stray characters
  for (const b of own) {
    const walker = document.createTreeWalker(b, NodeFilter.SHOW_TEXT);
    for (let t = walker.nextNode(); t; t = walker.nextNode()) {
      const p = t.parentElement;
      if (!t.textContent.trim() || p.closest('a, button, svg, script, style, noscript, .sitebar__pagelabel') || !shown(p)) continue;
      bad.push(`stray text "${t.textContent.trim().slice(0, 12)}" in the bar outside any item`);
    }
    for (const s of b.querySelectorAll('[role=separator], hr, [class*="sep"], [class*="divider"]')) {
      if (!shown(s)) continue;
      const sib = [...s.parentElement.children].filter(shown), i = sib.indexOf(s);
      if (i <= 0 || i >= sib.length - 1) bad.push(`a separator (${s.className || s.tagName}) without an item on both sides`);
    }
  }
  const brand = document.querySelector('header.sitebar .sitebar__brand');
  if (brand && !(brand.querySelector('svg') && shown(brand.querySelector('svg')) && brand.textContent.trim() === 'goat'))
    bad.push('the wordmark is not the goat mark plus the word goat');
  return bad.map(x => state + ': ' + x);
}"""


# The look of the bar's items, compared across pages: a page's own CSS must never restyle the bar.
STYLE = r"""() => [...document.querySelectorAll('header.sitebar a, header.sitebar button')].filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden')
  .map(e => { const s = getComputedStyle(e), r = e.getBoundingClientRect();
    const cur = e.matches('[aria-current]') || e.closest('[data-current]');  // the current page and group are marked on purpose
    return [e.className, s.fontFamily, s.fontSize, s.fontWeight, s.letterSpacing, cur ? 'current' : s.color, Math.round(r.height), Math.round(r.width)].join(' | '); })"""
MKDOCS = ["", "manifesto/", "design/architecture-spine/"]


def serve(root):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    handler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}/"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    from playwright.sync_api import sync_playwright
    base = sys.argv[1] if sys.argv[1].startswith("http") else serve(os.path.abspath(sys.argv[1]))
    base = base.rstrip("/") + "/"
    pages = sys.argv[2:] or list(sitebar.PAGES) + MKDOCS
    looks = {}
    ref = sitebar.canonical(sitebar.top("goat/"), "goat/")
    failures = 0
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        for page_path in pages:
            raw = urllib.request.urlopen(base + page_path).read().decode("utf-8")
            problems = []
            mk = page_path not in sitebar.PAGES
            bar = sitebar.canonical(raw, page_path)
            if mk:
                if bar is not None:
                    problems.append("markup: an MkDocs page carries the site bar beside its own header")
            elif bar is None:
                problems.append("markup: no site bar written by sitebar.py")
            elif bar != ref:
                problems.append("markup: the site bar differs from the canonical one in docs/design-system/sitebar.py")
            for w in WIDTHS:
                ctx = browser.new_context(viewport={"width": w, "height": 900})
                pg = ctx.new_page()
                pg.goto(base + page_path, wait_until="load")
                pg.evaluate("document.fonts.ready.then(() => 0)")
                pg.wait_for_timeout(50)
                problems += [f"{w}px {x}" for x in pg.evaluate(PROBE, ("mk:" if mk else "") + "closed")]
                if not mk:
                    look = pg.evaluate(STYLE)
                    ref_look = looks.setdefault(w, (page_path, look))
                    for a, b in zip(look, ref_look[1]):
                        fa, fb = a.split(" | "), b.split(" | ")
                        if "current" in (fa[5], fb[5]):  # a current mark on either page is not a difference
                            fa[5] = fb[5] = "current"
                        if fa != fb:
                            problems.append(f"{w}px the site bar looks different from {ref_look[0] or 'goat/'}'s: {a} vs {b}")
                            break
                    if len(look) != len(ref_look[1]):
                        problems.append(f"{w}px the site bar shows {len(look)} items, {ref_look[0]} shows {len(ref_look[1])}")
                # each menu open in turn: the groups (or the phone menu), then "On this page"
                for sel in ("header.sitebar .sitebar__toggle", "header.sitebar .sitebar__group > button", "header.sitebar .sitebar__contents"):
                    for i in range(pg.locator(sel).count()):
                        btn = pg.locator(sel).nth(i)
                        if not btn.is_visible():
                            continue
                        name = btn.inner_text().strip().split("\n")[0]
                        btn.click()
                        pg.wait_for_timeout(250)  # let the menu's transitions settle
                        problems += [f"{w}px {x}" for x in pg.evaluate(PROBE, ("mk:" if mk else "") + f'"{name}" open')]
                        pg.keyboard.press("Escape")
                        if sel.endswith("toggle"):
                            break
                ctx.close()
            seen = list(dict.fromkeys(problems))
            if seen:
                failures += 1
                print(f"navcheck: {page_path}: {len(seen)} problems")
                limit = None if os.environ.get("NAVCHECK_ALL") else 12
                for x in seen[:limit]:
                    print(f"  {x}")
                if limit and len(seen) > limit:
                    print(f"  ... and {len(seen) - limit} more (NAVCHECK_ALL=1 lists them all)")
            else:
                print(f"navcheck: {page_path or '(home)'}: one bar, every label whole at {', '.join(map(str, WIDTHS))} px")
        browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
