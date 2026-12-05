"""goat explainer scenes: house tokens and scene templates on Manim Community Edition.

A scene file does `from goatvid import *` and declares `class Explainer(GoatScene)`.
GoatScene reads script.yaml and build/timing.json from $EXPLAINER_DIR, gives every beat
exactly the time its narration takes, and draws each beat with the template the script
names. A beat with `template: custom` calls `beat_<id>(self, p, cues, end)` on the subclass.
Manim renders only scenes defined in the file it is given, so a scene file always declares
`class Explainer(GoatScene)`, even when it adds nothing.

Design: goatdocs docs/design/explainer-video.md. Tokens: docs/design-system/colors_and_type.css.
"""
import json
import os
import pathlib
import textwrap

import yaml
from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN, NORMAL, BOLD,
    Arrow, Circle, DashedLine, Dot, FadeIn, FadeOut, Line, MoveAlongPath, Create, ImageMobject, Group,
    Rectangle, Scene, Text, VGroup, AddTextLetterByLetter, config,
)

# ---- Colour: the dark tactical mode of colors_and_type.css. Video has one mode. ----
INK_0 = "#06090a"      # --c-ink-0, page
INK_2 = "#11171a"      # --c-ink-2, panel
INK_3 = "#161e22"      # --c-ink-3, card
LINE = "#3a474e"       # --c-line-2, visible border
LINE_3 = "#4e5d66"     # --c-line-3, selected border
FG_0 = "#e8ece9"       # --c-fog-0, high-emphasis text
FG_1 = "#b9c2bd"       # --c-fog-1, body
FG_2 = "#8a958f"       # --c-fog-2, muted, labels
FG_3 = "#5d6661"       # --c-fog-3, faint: a cut or idle thing
GREEN = "#20964f"      # --c-green-mid, brand
GREEN_HI = "#34d97e"   # --c-green-hi, live, active
GREEN_FLARE = "#6cf5a8"  # --c-green-flare, cursor
AMBER = "#d9a834"      # --c-amber, degraded

# ---- Type: Geist and Geist Mono, installed user-locally by setup.sh. ----
SANS = "Geist"
MONO = "Geist Mono"
SIZE = {"display": 64, "h1": 48, "body": 36, "label": 28}
MIN_SIZE = 28  # 'Hxg' is 33 px tall at 720p at this size

# ---- Motion. House UI motion is 90-240 ms; a viewer of a video needs longer. ----
DUR = {"fast": 0.3, "base": 0.6, "slow": 1.0, "crossfade": 0.4}

# ---- Safe area in Manim units (frame 14.22 x 8). Below SAFE_BOTTOM is the caption band. ----
SAFE_X = 6.2
SAFE_TOP = 3.5
SAFE_BOTTOM = -2.3


def house(t: float) -> float:
    """cubic-bezier(0.2, 0, 0.2, 1), the design system's ease. No overshoot."""
    x1, y1, x2, y2 = 0.2, 0.0, 0.2, 1.0
    lo, hi = 0.0, 1.0
    for _ in range(30):
        s = (lo + hi) / 2
        x = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s ** 2 * x2 + s ** 3
        lo, hi = (s, hi) if x < t else (lo, s)
    s = (lo + hi) / 2
    return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s ** 2 * y2 + s ** 3


def T(text: str, size: str = "body", color: str = FG_1, mono: bool = False,
      bold: bool = False, wrap: int | None = None) -> Text:
    """The only way a scene puts words on screen. Sizes come from SIZE, never free."""
    if size not in SIZE:
        raise ValueError(f"size {size!r} is not one of {sorted(SIZE)}")
    if wrap:
        text = "\n".join(textwrap.wrap(text, wrap, break_on_hyphens=False, break_long_words=False))
    if mono and size == "label":
        text = text.upper()
    return Text(text, font=MONO if mono else SANS, font_size=SIZE[size], color=color,
                weight=BOLD if bold else NORMAL, line_spacing=0.9)


def cursor(next_to=None, height: float = 0.5) -> Rectangle:
    c = Rectangle(width=height * 0.45, height=height, stroke_width=0,
                  fill_color=GREEN_FLARE, fill_opacity=1)
    if next_to is not None:
        last = next_to[-1] if len(next_to) else next_to  # the last glyph, so the cursor follows the words
        c.next_to(last, RIGHT, buff=0.12).align_to(last, DOWN)
    return c


def _load(path: pathlib.Path):
    with open(path) as f:
        return yaml.safe_load(f) if path.suffix in (".yaml", ".yml") else json.load(f)


class GoatScene(Scene):
    """Plays script.yaml beat by beat against build/timing.json."""

    def setup(self):
        root = pathlib.Path(os.environ["EXPLAINER_DIR"])
        self.script = _load(root / "script.yaml")
        self.timing = _load(root / "build" / "timing.json")
        self.camera.background_color = INK_0
        self.root = root
        self._on_screen = Group()

    # -- clock: every play and wait goes through these, so a beat ends on its narration --
    def go(self, *anims, run_time: float = DUR["base"]):
        self.play(*anims, run_time=run_time, rate_func=house)

    def until(self, t: float):
        """Wait until scene time t. Reads the renderer's clock, which counts whole frames."""
        now = self.renderer.time
        if t > now + 0.5 / config.frame_rate:
            self.wait(t - now)

    def keep(self, *mobs):
        self._on_screen.add(*mobs)

    def construct(self):
        by_id = {b["id"]: b for b in self.script["beats"]}
        for bt in self.timing["beats"]:
            beat = by_id[bt["id"]]
            start = bt["start"]
            self.until(start)
            if len(self._on_screen):
                self.go(FadeOut(self._on_screen), run_time=DUR["crossfade"])
                self.remove(self._on_screen)
                self._on_screen = Group()
            cues = [start + c["start"] for c in bt["cues"]]
            dur = start + bt["dur"]
            tpl = beat.get("template", "custom")
            fn = getattr(self, f"beat_{beat['id']}", None) if tpl == "custom" else getattr(self, f"tpl_{tpl}")
            if fn is None:
                raise SystemExit(f"beat {beat['id']}: template custom needs beat_{beat['id']} on the scene")
            fn(beat.get("params", {}) or {}, cues, dur)
            self.until(dur)

    # ------------------------------------------------------------------ templates
    def tpl_title(self, p, cues, end):
        eyebrow = T(p.get("eyebrow", "goat explainer"), "label", GREEN_HI, mono=True)
        title = T(p["title"], "display", FG_0, bold=True, wrap=28)
        group = VGroup(eyebrow, title).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        if p.get("sub"):
            group.add(T(p["sub"], "body", FG_2, wrap=52))
            group.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        group.move_to(ORIGIN + UP * 0.6).to_edge(LEFT, buff=1.2)
        cur = cursor(title, 0.6)
        self.go(FadeIn(group, shift=UP * 0.15), run_time=DUR["slow"])
        self.go(FadeIn(cur), run_time=DUR["fast"])
        self.keep(group, cur)

    def tpl_character(self, p, cues, end):
        """A cast still (generated, never drawn in code) filling the frame, the character in its
        right third; words in the left part: an optional heading, then `text` (one sentence) or
        `items` revealed one per cue."""
        img = ImageMobject(str(self.root / p["image"]))
        img.set_resampling_algorithm(2)  # bicubic
        img.scale_to_fit_width(config.frame_width)
        if img.height < config.frame_height:
            img.scale_to_fit_height(config.frame_height)
        self.go(FadeIn(img), run_time=DUR["base"])
        self.keep(img)
        left = -6.0
        head = []
        if p.get("heading"):
            h = T(p["heading"], "label", GREEN_HI, mono=True)
            h.move_to([0, SAFE_TOP - 0.4, 0]).align_to([left, 0, 0], LEFT)
            self.go(FadeIn(h), run_time=DUR["fast"])
            head = [h]
        if p.get("text"):
            t = T(p["text"], "h1", FG_0, wrap=20).move_to([0, 0.8, 0]).align_to([left, 0, 0], LEFT)
            self.go(FadeIn(t, shift=UP * 0.1), run_time=DUR["slow"])
            self.keep(t)
        items = VGroup(*[T(it, "body", FG_0, wrap=22) for it in p.get("items", [])])
        if len(items):
            items.arrange(DOWN, aligned_edge=LEFT, buff=0.4)
            if items.height > SAFE_TOP - SAFE_BOTTOM - 1.2:  # keep the words off the caption band
                raise SystemExit("character: too many items for one screen; split the beat")
            items.move_to([0, 0.6, 0]).align_to([left, 0, 0], LEFT)
            if head and items.get_top()[1] > SAFE_TOP - 0.9:
                items.align_to([0, SAFE_TOP - 0.9, 0], UP)
            for i, it in enumerate(items):
                self.until(cues[min(i, len(cues) - 1)])
                self.go(FadeIn(it, shift=RIGHT * 0.15), run_time=DUR["base"])
            self.keep(items)
        self.keep(*head)

    def tpl_statement(self, p, cues, end):
        """The idea in one sentence, typed by the cursor: the host's mark on screen."""
        text = T(p["text"], "h1", FG_0, wrap=34).move_to(UP * 0.6)
        self.go(AddTextLetterByLetter(text, time_per_char=0.03),
                run_time=min(0.03 * len(p["text"]), max(1.0, (end - cues[0]) * 0.6)))
        cur = cursor(text, 0.5)
        self.go(FadeIn(cur), run_time=DUR["fast"])
        self.keep(text, cur)
        if p.get("note"):
            self.until(cues[-1])
            n = T(p["note"], "label", FG_2, mono=True).next_to(text, DOWN, buff=0.6).align_to(text, LEFT)
            self.go(FadeIn(n), run_time=DUR["base"])
            self.keep(n)

    def tpl_process(self, p, cues, end):
        rows = VGroup()
        for i, s in enumerate(p["steps"], 1):
            num = T(f"{i:02d}", "label", FG_3, mono=True)
            txt = T(s, "body", FG_3, wrap=44)
            rows.add(VGroup(num, txt).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        rows.move_to(UP * 0.6).to_edge(LEFT, buff=1.2)
        if p.get("heading"):  # rows start below the heading, never under it
            rows.align_to([0, SAFE_TOP - 0.9, 0], UP)
        head = self._heading(p)
        for i, row in enumerate(rows):
            self.until(cues[min(i, len(cues) - 1)])
            anims = [FadeIn(row, shift=RIGHT * 0.15)]
            if i:
                anims += [rows[i - 1][0].animate.set_color(FG_2), rows[i - 1][1].animate.set_color(FG_2)]
            row[0].set_color(GREEN_HI)
            row[1].set_color(FG_0)
            self.go(*anims, run_time=DUR["base"])
        self.keep(rows, *head)

    def tpl_comparison(self, p, cues, end):
        cols = []
        for side, x in (("left", -3.2), ("right", 3.2)):
            s = p[side]
            head = T(s["title"], "label", GREEN_HI if side == "left" else FG_2, mono=True)
            items = VGroup(*[T(it, "body", FG_1, wrap=26) for it in s["items"]])
            items.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            col = VGroup(head, items).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
            col.move_to([x, 0, 0]).align_to([0, SAFE_TOP - 0.9, 0], UP)
            cols.append(col)
        rule = Line([0, SAFE_TOP - 0.6, 0], [0, SAFE_BOTTOM + 0.3, 0], color=LINE, stroke_width=2)
        head = self._heading(p)
        self.go(FadeIn(cols[0][0]), FadeIn(cols[1][0]), Create(rule), run_time=DUR["base"])
        items = list(cols[0][1]) + list(cols[1][1])  # left column first, then right: one item per cue
        for i, it in enumerate(items):
            self.until(cues[min(i, len(cues) - 1)])
            self.go(FadeIn(it, shift=DOWN * 0.1), run_time=DUR["base"])
        self.keep(*cols, rule, *head)

    def tpl_quote(self, p, cues, end):
        q = T(p["text"], "h1", FG_0, wrap=36)
        src = T(p["source"], "label", FG_2, mono=True)
        bar = Line(UP, DOWN, color=GREEN, stroke_width=6)
        g = VGroup(q, src).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(UP * 0.6)
        bar.set_height(g.height).next_to(g, LEFT, buff=0.4)
        self.go(Create(bar), FadeIn(q), run_time=DUR["slow"])
        self.go(FadeIn(src), run_time=DUR["base"])
        self.keep(bar, q, src)

    def tpl_end_card(self, p, cues, end):
        title = T(p.get("title", "goat"), "h1", FG_0, bold=True)
        lines = VGroup(*[T(l, "body", FG_1, wrap=52) for l in p.get("lines", [])])
        g = VGroup(title, *lines)
        if p.get("url"):
            g.add(T(p["url"], "body", GREEN_FLARE, mono=True))
        g.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.5).to_edge(LEFT, buff=1.2)
        self.go(FadeIn(g, shift=UP * 0.1), run_time=DUR["slow"])
        self.keep(g)

    def _heading(self, p):
        if not p.get("heading"):
            return []
        h = T(p["heading"], "label", FG_2, mono=True).to_corner(UP + LEFT, buff=0.6)
        self.go(FadeIn(h), run_time=DUR["fast"])
        return [h]

    def tpl_diagram(self, p, cues, end):
        """Boxes and labelled arrows, built one step per cue. Coordinates in grid units:
        x in -6..6, y in -2..3.5. steps[k] lists the box ids and arrow ids revealed at cue k."""
        self.tpl_map(p, cues, end)

    def tpl_map(self, p, cues, end):
        """Nodes, site boxes and links, with one list of actions per cue:
        show [ids] | cut a-b | restore a-b | pulse a-b | highlight [ids] | dim [ids] | note text"""
        nodes, links, labels = {}, {}, {}
        for s in p.get("sites", []):
            box = Rectangle(width=s["w"], height=s["h"], stroke_color=LINE, stroke_width=2,
                            fill_color=INK_2, fill_opacity=1).move_to([s["x"], s["y"], 0])
            lab = T(s["label"], "label", FG_2, mono=True).next_to(box, UP, buff=0.15).align_to(box, LEFT)
            nodes[s["id"]] = VGroup(box, lab)
        for n in p.get("nodes", []):
            if n.get("kind") == "box":
                shape = Rectangle(width=n.get("w", 2.6), height=n.get("h", 1.0), stroke_color=LINE_3,
                                  stroke_width=2, fill_color=INK_3, fill_opacity=1)
                lab = T(n["label"], "label", FG_1, mono=True).move_to(shape)
                g = VGroup(shape, lab)
            else:
                shape = Circle(radius=0.22, stroke_color=GREEN_HI, stroke_width=3,
                               fill_color=INK_3, fill_opacity=1)
                g = VGroup(shape)
                if n.get("label"):
                    g.add(T(n["label"], "label", FG_2, mono=True).next_to(shape, DOWN, buff=0.15))
            g.move_to([n["x"], n["y"], 0]) if n.get("kind") == "box" else g.shift(
                [n["x"], n["y"], 0] - shape.get_center())
            nodes[n["id"]] = g

        def anchor(i):
            return nodes[i][0]

        for spec in p.get("links", []):
            a, b = spec[0], spec[1]
            lid = f"{a}-{b}"
            ln = Line(anchor(a).get_center(), anchor(b).get_center(), color=GREEN_HI, stroke_width=4)
            ln.put_start_and_end_on(*_trim(anchor(a), anchor(b)))
            links[lid] = ln
            if len(spec) > 2:
                labels[lid] = T(spec[2], "label", FG_2, mono=True).move_to(ln.get_center() + UP * 0.3)

        def find(i):
            if i in nodes:
                return nodes[i]
            if i in links:
                return VGroup(links[i], labels[i]) if i in labels else links[i]
            raise SystemExit(f"map: no node or link {i!r}")

        shown = VGroup()
        note = None
        steps = p.get("steps", [])
        head = self._heading(p)
        for k, step in enumerate(steps):
            self.until(cues[min(k, len(cues) - 1)])
            anims = []
            for act in step:
                (verb, arg), = act.items()
                ids = arg if isinstance(arg, list) else [arg]
                if verb == "show":
                    for i in ids:
                        m = find(i)
                        shown.add(m)
                        anims.append(Create(m) if i in links else FadeIn(m))
                elif verb == "cut":
                    for i in ids:
                        ln = links[i]
                        dashed = DashedLine(ln.get_start(), ln.get_end(), color=FG_3, stroke_width=4,
                                            dash_length=0.12)
                        anims.append(ln.animate.become(dashed))
                elif verb == "restore":
                    for i in ids:
                        ln = links[i]
                        anims.append(ln.animate.become(Line(ln.get_start(), ln.get_end(), color=GREEN_HI,
                                                            stroke_width=4)))
                elif verb == "pulse":
                    for i in ids:
                        a, b = i.split(">") if ">" in i else i.split("-")
                        path = Line(anchor(a).get_center(), anchor(b).get_center())
                        path.put_start_and_end_on(*_trim(anchor(a), anchor(b)))
                        d = Dot(path.get_start(), radius=0.09, color=GREEN_FLARE)
                        self.add(d)
                        anims.append(MoveAlongPath(d, path))
                        self._pulses = getattr(self, "_pulses", []) + [d]
                elif verb == "highlight":
                    for i in ids:
                        anims.append(find(i)[0].animate.set_stroke(GREEN_HI, width=4))
                elif verb == "dim":
                    for i in ids:
                        anims.append(find(i).animate.set_opacity(0.35))
                elif verb == "note":
                    new = T(arg, "body", FG_0, wrap=48).to_edge(UP, buff=0.5)
                    anims.append(FadeIn(new) if note is None else note.animate.become(new))
                    note = note or new
                else:
                    raise SystemExit(f"map: unknown action {verb!r}")
            self.go(*anims, run_time=DUR["slow"])
            for d in getattr(self, "_pulses", []):
                self.remove(d)
            self._pulses = []
        self.keep(shown, *head)
        if note is not None:
            self.keep(note)


def _trim(a, b):
    """Start and end points on the edges of two mobjects, not their centres."""
    import numpy as np
    pa, pb = a.get_center(), b.get_center()
    v = pb - pa
    n = np.linalg.norm(v)
    if n == 0:
        return pa, pb
    u = v / n

    def edge(m, p, d):
        hw, hh = m.width / 2, m.height / 2
        tx = hw / abs(d[0]) if d[0] else float("inf")
        ty = hh / abs(d[1]) if d[1] else float("inf")
        return p + d * min(tx, ty)
    return edge(a, pa, u), edge(b, pb, -u)


__all__ = [n for n in dir() if not n.startswith("_")]
