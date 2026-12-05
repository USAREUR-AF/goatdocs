# Scene templates

Each beat names a template in `script.yaml` and gives it `params`. The template reveals one
element per caption cue, so the picture changes as the sentence about it starts. Templates
live in `tool/goatvid.py`; colours, sizes and motion are the tokens at its top, taken from
`docs/design-system/colors_and_type.css` and `docs/design/explainer-video.md` §3.

The frame is 14.22 by 8 Manim units, origin at the centre. Keep content within x -6.2..6.2
and y -2.3..3.5; below y -2.3 is the caption band.

| Template | params | Reveals per cue |
|---|---|---|
| `title` | `title`, `sub`, `eyebrow` (default `goat explainer`) | all at once, then the cursor |
| `statement` | `text` (one sentence, wraps at 34 characters), `note` (a mono label shown at the last cue) | types `text`, then the cursor |
| `process` | `steps` (list of strings), `heading` | step k at cue k; the current step in accent, earlier ones muted |
| `comparison` | `left: {title, items}`, `right: {title, items}`, `heading` | left items, then right items, one per cue; the left heading is the accent |
| `quote` | `text`, `source` | all at once |
| `end_card` | `title`, `lines`, `url` | all at once |
| `map` | `sites`, `nodes`, `links`, `steps`, `heading` | `steps[k]` at cue k |
| `diagram` | as `map`, with `kind: box` nodes | `steps[k]` at cue k |
| `character` | `image` (a cast still in the explainer's `cast/`, the character in its right third), `heading`, `text` or `items` | the still, then `text`, or `items` one per cue, in the left part |
| `custom` | anything | whatever `beat_<id>` does |

## map and diagram

```yaml
params:
  heading: two sites, one link
  sites:                     # panels with a mono label above
    - {id: A, label: site a, x: -3.6, y: 0.1, w: 5.0, h: 3.8}
  nodes:                     # a machine (circle) or, with kind: box, a labelled box
    - {id: a1, x: -4.8, y: 1.1, label: optional}
    - {id: api, kind: box, label: portal, x: 0, y: 1, w: 2.6, h: 1.0}
  links:                     # [from, to] or [from, to, label]; id is "from-to"
    - [a1, a2]
  steps:                     # one list of actions per cue
    - [{show: [A, a1, a2]}]
    - [{show: [a1-a2]}]
    - [{pulse: [a1>a2]}]          # a dot travels the link, in that direction
    - [{cut: a1-a2}]              # solid green becomes dashed grey
    - [{restore: a1-a2}]
    - [{highlight: [a1]}, {dim: [A]}]
    - [{note: "one line across the top"}]
```

State is shown by pattern and grey, never by red: live is solid green, cut is dashed grey,
out of scope is dimmed.

## Custom beats

```python
from goatvid import *

class Explainer(GoatScene):          # Manim renders only classes defined in this file
    def beat_layers(self, p, cues, end):
        rows = VGroup(*[T(s, "body", FG_1) for s in p["layers"]]).arrange(DOWN, buff=0.4)
        for i, row in enumerate(rows):
            self.until(cues[min(i, len(cues) - 1)])   # start each reveal on its cue
            self.go(FadeIn(row), run_time=DUR["base"])
        self.keep(rows)                                # faded out when the next beat starts
```

- Words only through `T(text, size, colour, mono=, bold=, wrap=)`, size one of `display`, `h1`, `body`, `label`; `check` refuses `Text(` in `scene.py`.
- Time only through `self.go(...)` and `self.until(t)`; the base class pads the beat to the end of its narration.
- Colours only from the constants in `goatvid.py`; durations from `DUR`; easing is `house`.
- No camera moves, no zoom, nothing that flashes.

## Character beats

A cast still is generated (goatdocs `docs/design/explainer-video.md` §4), never drawn in code.
Ask for the character in the right third of a 16:9 frame with the left two thirds empty dark
slate, so the template's words have room. Copy the chosen still into the explainer's `cast/`
folder and commit it with the script.
