#!/usr/bin/env python3
"""Render every goat page with Playwright and fail when its navigation is broken.

  python .github/pages/navcheck.py <site-dir | base-url> [<page> ...]

<page> is a path such as goat/security/ (default: every page in docs/design-system/sitebar.py).
Each page is loaded at 360, 390, 768, 1024, 1440 and 1920 px wide, with its menus closed and
then with each menu open, and the check fails when:

  - there is more than one top bar (a strip above the site bar, a second sticky bar, the old sitenav);
  - a navigation label is cut: its scrollWidth exceeds its clientWidth, it runs outside the window or
    outside a box that clips it, or a row of links overflows and hides some of them;
  - a navigation label wraps to two lines;
  - two navigation items overlap;
  - a separator, or a stray character such as a dot, sits in the bar without an item on both sides;
  - the wordmark is not the mark plus the word goat;
  - the site bar's markup differs from the canonical one written by sitebar.py.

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

WIDTHS = (360, 390, 768, 1024, 1440, 1920)

# Runs in the page. Returns a list of problems in the current state.
PROBE = r"""(state) => {
  const bad = [];
  const vw = document.documentElement.clientWidth;
  const shown = e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect();
    return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0 && e.getClientRects().length > 0; };
  const label = e => (e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40) || e.tagName;
  const bars = [...document.querySelectorAll('header.sitebar, header.sitenav, .sitenav, nav.goat-tree, body > header, body > nav')]
    .filter(e => !e.matches('.sitebar-pager') && (e.matches('.sitebar, .sitenav, .goat-tree') || e.getBoundingClientRect().height < 160)).filter((e, i, a) => a.indexOf(e) === i && shown(e) && !a.some(o => o !== e && o.contains(e)));
  window.scrollTo(0, 0);
  const tops = bars.filter(e => e.getBoundingClientRect().top < 140);
  if (!document.querySelector('header.sitebar')) bad.push('no site bar (header.sitebar)');
  if (tops.length > 1) bad.push(`${tops.length} top bars: ${tops.map(e => e.tagName.toLowerCase() + '.' + [...e.classList].join('.')).join(', ')}`);
  for (const e of document.querySelectorAll('body *')) {
    const s = getComputedStyle(e);
    if ((s.position === 'sticky' || s.position === 'fixed') && shown(e) && !e.closest('header.sitebar') && !e.matches('header.sitebar')) {
      const r = e.getBoundingClientRect();
      if (r.top <= 1 && r.width > vw * 0.5 && r.height < 160) bad.push(`a second bar stuck to the top: ${e.tagName.toLowerCase()}.${[...e.classList].join('.')}`);
    }
  }
  // every label in every bar, and in every open menu
  const items = [];
  const onTop = e => { const r = e.getBoundingClientRect(); const x = Math.min(Math.max(r.left + r.width / 2, 0), vw - 1), y = r.top + r.height / 2;
    if (y < 0 || y >= window.innerHeight) return true; const t = document.elementFromPoint(x, y); return !t || e.contains(t) || t.contains(e); };
  for (const b of bars) for (const e of b.querySelectorAll('a, button')) if (shown(e) && onTop(e)) items.push(e);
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
  for (const b of bars) for (const s of b.querySelectorAll('*')) {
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
  for (const b of bars) {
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
    pages = sys.argv[2:] or list(sitebar.PAGES)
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
            bar = sitebar.canonical(raw, page_path)
            if bar is None:
                problems.append("markup: no site bar written by sitebar.py")
            elif bar != ref:
                problems.append("markup: the site bar differs from the canonical one in docs/design-system/sitebar.py")
            for w in WIDTHS:
                ctx = browser.new_context(viewport={"width": w, "height": 900})
                pg = ctx.new_page()
                pg.goto(base + page_path, wait_until="load")
                pg.evaluate("document.fonts.ready.then(() => 0)")
                pg.wait_for_timeout(50)
                problems += [f"{w}px {x}" for x in pg.evaluate(PROBE, "closed")]
                # each menu open in turn: the groups (or the phone menu), then "On this page"
                for sel in ("header.sitebar .sitebar__toggle", "header.sitebar .sitebar__group > button", "header.sitebar .sitebar__pagebtn"):
                    for i in range(pg.locator(sel).count()):
                        btn = pg.locator(sel).nth(i)
                        if not btn.is_visible():
                            continue
                        name = btn.inner_text().strip().split("\n")[0]
                        btn.click()
                        pg.wait_for_timeout(250)  # let the menu's transitions settle
                        problems += [f"{w}px {x}" for x in pg.evaluate(PROBE, f'"{name}" open')]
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
                print(f"navcheck: {page_path}: one site bar, every label whole at {', '.join(map(str, WIDTHS))} px")
        browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
