---
name: explainer
description: Make a goat explainer video, a narrated animation of 1 to 5 minutes that teaches one idea to someone who does not work on goat, rendered on our own machines with Manim, a local Kokoro voice and FFmpeg, with captions burned in and as WebVTT and a still version. Use whenever asked for an explainer, an explainer video, an animated explanation, a short educational video, "a video like the one in Jurassic Park", a narrated walkthrough of how something in goat works, or a video version of a doc; when an existing explainer needs a change, a re-voice or a re-render; and when reviewing one before it is shown. For an explainer not for an open audience, goatprivate's explainer-private skill adds its rules to this one.
audience: both
---

# Explainer

An explainer takes a viewer who does not work on goat from a question they already have to
one idea they can repeat, in 1 to 5 minutes. The format, the design system for video, the
host and the toolchain are decided in goatdocs
[`docs/design/explainer-video.md`](../../../docs/design/explainer-video.md); this skill is the
method. Its references hold the detail:

| File | Read it for |
|---|---|
| [`references/script.md`](references/script.md) | writing the script: beat order, sentences for the ear, `script.yaml` |
| [`references/scenes.md`](references/scenes.md) | the scene templates, their parameters, and custom beats |
| [`references/review.md`](references/review.md) | the checks before an explainer is shown |
| `tool/setup.sh`, `tool/explainer.py`, `tool/goatvid.py` | install, build and check; the templates and tokens |

`docs/explainers/site-loses-its-link/` is a finished example; read its `script.yaml` before
writing a new one.

## 0. Install once

```bash
bash <this skill>/tool/setup.sh
```

The script installs everything under `~/.local/share/goat-explainer` and `~/.local/share/fonts/goat-explainer`,
pinned by version and sha256: Manim CE, FFmpeg with libass, Kokoro-82M and Geist. Nothing goes system-wide,
and nothing needs an account or a key. Every command below runs with
`PY=~/.local/share/goat-explainer/env/bin/python` and `X=<this skill>/tool/explainer.py`.

## 1. Pin the idea before anything else

Write the one sentence the explainer exists to say, and the viewer who will hear it. If the
sentence needs "and", there are two explainers. Find the sources the sentence rests on: a
design doc, a reference page, an ADR. A claim with no source is not in the explainer.

```bash
$PY -I $X new docs/explainers/<slug> --slug <slug> --title "<title>"
```

## 2. Write the script

Follow [`references/script.md`](references/script.md): hook, the idea, mechanism, limits,
why it matters, close. One sentence per caption cue, one change on screen per cue. Read the
script aloud against the idea before building anything.

## 3. Storyboard in the script

Give each beat its template and parameters ([`references/scenes.md`](references/scenes.md)).
A `map` or `diagram` beat has one list of actions per cue. Write `scene.py` only for a
beat no template draws, as `beat_<id>` on `class Explainer(GoatScene)`.

## 4. Voice, then a draft render

```bash
$PY -I $X voice  docs/explainers/<slug>
$PY -I $X render docs/explainers/<slug> --quality l     # 480p15, about 10 s: the layout probe
$PY -I $X assemble docs/explainers/<slug>
```

Open every file in `stills/` and read it at its own size (1280x720): overlaps, clipped
words, anything on screen the narration does not use. Fix the script and repeat the draft,
not the full render. Voicing re-synthesises only cues whose text changed. On a shared
machine voicing uses 4 threads (`EXPLAINER_THREADS`); voice long explainers one at a time.

## 5. The full render, assembled and checked

```bash
$PY -I $X render   docs/explainers/<slug>             # 1080p30
$PY -I $X assemble docs/explainers/<slug>
$PY -I $X check    docs/explainers/<slug>
```

`check` exits non-zero on any failure. Then do the person checks in
[`references/review.md`](references/review.md): watch it once with sound, and read the
script against the idea.

## 6. Ship it

Commit `script.yaml`, `scene.py` if any, `<slug>.mp4`, `<slug>.vtt`, `stills/` and
`.gitignore` (which ignores `build/`). A file over 25 MB goes to a release asset and the
README of the explainer links it. Run the repository's leak gate before any push; branch,
`git commit -S -s`, one explainer per pull request.

## Rules that decide everything else

- **One idea.** Every beat serves the sentence in `idea`. Cut a beat that does not.
- **Nothing beyond the sources.** Status words are the repositories': built, measured, designed, not built.
- **No character, no jokes about goat.** The host is a voice; on screen it is the cursor. No mascot, no generated host shots.
- **House design only.** Tokens, type, sizes and motion come from `goatvid.py`, which takes them from the design system. Words on screen only through `T()`.
- **Captions always,** burned in and as `<slug>.vtt`; a still version always.
- **Local only.** No hosted voice, no hosted video model, no metered service. A public explainer still renders on our machines.
- **Nothing of a real deployment** in a public explainer: the example goatnet `zagros`, documentation addresses, `example.org`. A private explainer goes through goatprivate's `explainer-private` skill and `--private`.
