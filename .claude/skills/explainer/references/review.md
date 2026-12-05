# Review before it is shown

An explainer is shown only when `explainer.py check` passes and a person has done the three
checks at the bottom. The check writes `build/check.json` and exits non-zero on any failure.

| Check | Passes when | If it fails |
|---|---|---|
| one idea | `idea` is one sentence | split the idea, or make two explainers |
| shape | `title` first, a `statement` beat, `end_card` last | reorder beats (references/script.md) |
| length | inside `target`, and `target` inside 60 to 300 s | cut sentences, not pauses |
| sourced | every beat but title and end card cites a source | add the source, or cut the claim |
| sources resolve | every `<repo>:<path>` exists in a checkout beside this one; nothing cited is undefined; a public explainer cites no goatprivate | fix the path; clone the repository beside this one |
| speaking rate | every beat at 120 to 175 words per minute | change `speed` in steps of 0.05 and re-voice |
| captions = script | the `.vtt` cues are the `say` lines word for word | re-run `voice` (it writes the `.vtt`) |
| caption lines | each cue at most 2 lines of 42 characters | split the sentence into two cues |
| caption speed | each cue at most 20 characters per second | shorten the sentence |
| av sync | video and narration lengths within 0.25 s | re-run `render` after `voice` |
| no flashing | no second with more than 3 opposing changes of 10% in mean luminance (WCAG 2.3.1) | remove the flashing element |
| file size | the `.mp4` at most 25 MB | ship it as a release asset |
| text sizes | `scene.py` draws words only through `T()` | replace `Text(` with `T(` |
| identifiers | public: only documentation addresses, `example.*` domains and public hosts | rename to the example goatnet `zagros`, `example.org`, RFC 5737 addresses |

The leak gate on the pull request is the final word for a public explainer; the tool's
identifier check is a first pass.

## Checks only a person does

1. **Every still, at 720p.** Open each file in `stills/`. Every word readable, nothing overlapping or clipped, nothing on screen the narration does not use.
2. **Watch it once with sound.** The voice says each word as written (add a `pronounce` entry if not), each change lands on its sentence, nothing feels rushed.
3. **Read the script against the idea.** Each beat serves the one sentence; nothing is claimed beyond its sources; status words match the sources'.
