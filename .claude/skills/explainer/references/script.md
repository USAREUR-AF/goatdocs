# Writing the script

The script is `script.yaml` in the explainer's directory. It holds everything that is said,
everything that is shown, and every source; the scene code, when there is any, only draws.

## Beats, in this order

| Beat | Template | Says | Length |
|---|---|---|---|
| Hook | `title` | the question the viewer already has, in their words | 1 to 2 sentences |
| The idea | `statement` | the answer in one sentence; the screen types the sentence in `params.text` | 1 to 2 sentences |
| Mechanism | `map`, `diagram` or `process` | how it works, one step per sentence; name each part before it is used | 3 to 6 sentences |
| Limits | `comparison` | what it does not do; what is built, designed, not built | 3 to 5 sentences |
| Why it matters | `statement` or `quote` | the consequence for the viewer | 1 to 3 sentences |
| Close | `end_card` | where the detail is | 1 sentence |

Between 60 and 300 seconds in all. A longer explainer repeats mechanism and limits for a
second step of the same idea; a second idea is a second explainer.

## Sentences for the ear

- 6 to 18 words. One clause where possible. Active voice.
- One sentence is one caption cue: at most 84 characters, so it fits two lines of 42.
- Say an acronym in full the first time, or do not use it.
- No parentheses, no "the former", no list read aloud; the screen carries lists.
- Second person to the viewer, first person plural for the project: "here are two sites", "we".
- No jokes, no exclamation marks, no superlatives. State the mechanism and let it carry.
- Each sentence matches one change on screen. Write the sentence and the change together.

## script.yaml

```yaml
slug: site-loses-its-link          # directory name and file stem of the outputs
title: When a site loses its link
audience: public                   # public (goatdocs) | private (goatprivate, with --private)
idea: <one sentence, the whole point>
target: [60, 120]                  # seconds; check fails outside it
voice: af_heart                    # the house voice; change only by listening to the whole explainer
speed: 0.8                         # checked by the 120-175 wpm rate check, not computed
lang: en-us
pronounce:                         # how the voice says a word; captions keep the spelling
  goatnet: goat net
sources:
  resilience: {title: "Mesh resilience", ref: "goatdocs:docs/reference/resilience.md"}
  web: {title: "WCAG 2.3.1", ref: "https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html"}
beats:
  - id: mechanism                  # unique; names the still and any custom beat_<id>
    template: map                  # references/scenes.md
    params: {...}
    say:                           # one string per caption cue, in order
      - "Here are two sites, each with a few machines."
    sources: [resilience]          # required on every beat but title and end_card
    hold: 1.0                      # optional extra seconds of silence after the beat
```

A source `ref` is `<repo>:<path>` for goatdocs, goatcore or goatstuff (checked against a
checkout beside this one), or an `https://` URL. A public explainer never cites goatprivate.

## Read it against the idea

Before voicing, read every `say` line aloud in order and ask, for each beat: does this serve
the idea, and does a source say it? Delete what fails either question.
