# Explainer videos: format, design system and toolchain

**Status:** designed. The skill (`.claude/skills/explainer/` here, and a private counterpart in goatprivate) and the first explainer are not built. The toolchain below was measured on a prototype of the tool on 2026-12-05; the numbers in §6 come from that run.

goat explains hard ideas to people who do not work on it in short narrated animations: two to five minutes, one idea, a voice that walks through the mechanism one step at a time, and two recurring characters, the goat and the inchworm. Each video is written as a script file and a scene file in a repository, rendered on our own machines with open-source tools and a local voice, and checked by a script before anyone sees it. Public explainers live in goatdocs; explainers that are not for an open audience live in goatprivate and never leave our machines.

## 1. What the reference teaches

The model is the animated segment in the visitor-centre scene of *Jurassic Park* (1993), in which a cartoon strand of DNA explains how the park cloned dinosaurs. Spielberg called it "a two-minute animated handbook for the audience" ([SlashFilm](https://www.slashfilm.com/876778/jurassic-parks-mr-dna-mascot-solved-a-major-problem-with-the-script)). Kurtz & Friends animated it by hand (storyboard, pencil test, final animation), and Spielberg approved it with no notes ([SyFy](https://www.syfy.com/index%2Ephp/syfy-wire/jurassic-park-mr-dna-scene-made-it-into-finished-movie-with-no-notes-from-steven-spielberg)).

What it does that we keep:

| It does | We keep it as |
|---|---|
| Starts from a question a character has just asked (where would dinosaur blood come from) ([Shmoop](https://www.shmoop.com/study-guides/jurassic-park-movie/scene-7-summary.html)) | The hook is the viewer's own question, in their words |
| Gives one controlling idea: DNA is "a blueprint for building a living thing" ([Filmsite](https://filmsite.org/jurassicpark.html)) | The idea in one sentence, said and shown early |
| Walks a causal chain of four or five steps: bite, amber, extraction, gaps, frog DNA | The mechanism, one step per sentence, one change on screen per step |
| Plants one detail that matters later (the frog DNA) | The limits beat: what the idea does not cover, stated plainly |
| Hands back to the scene it interrupted | The end card sends the viewer to the document with the detail |

What we do not keep: its character, look, voice and jokes. Our own cast (§4) carries the warmth; comedy about goat's own concepts is ruled out.

The craft of later explainers agrees on the same points. Grant Sanderson (3Blue1Brown) builds every animation in code with Manim and holds that "every movement on the screen should be deliberate, with an identifiable purpose" ([3b1b FAQ](https://www.3blue1brown.com/faq/)); he records the voice-over and then edits to it ([Dwarkesh Podcast](https://www.dwarkesh.com/p/grant-sanderson)). Kurzgesagt publishes a source sheet for every video, and its narration sets the timing for the animation ([kurzgesagt.org](https://kurzgesagt.org/youtube/)). Vox producers build a video on one primary document and list their sources ([The Explainers](https://theexplainers.substack.com/p/making-the-trivialnontrivial-how)).

Research on learning from narrated animation (Mayer, [Research-Based Principles for Designing Multimedia Instruction](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf), 2023; median effect size d) gives the rules the format is built on:

| Principle | Rule in this format | d |
|---|---|---|
| Temporal contiguity | Each sentence and the change it describes happen together: one cue, one reveal | 1.31 |
| Modality | Words are spoken; the screen holds pictures and short labels, not paragraphs | 1.00 |
| Personalization | Conversational second person ("your site", "here are two sites") | 1.00 |
| Coherence | Nothing on screen that the narration does not use; no decoration, no music bed | 0.86 |
| Pre-training | Name the parts (site, machine, tunnel) before the mechanism uses them | 0.78 |
| Voice | A natural voice; the voice is chosen by listening, §5 | 0.74 |
| Signaling | Accent colour, the cursor and the characters' own light mark the one thing to look at | 0.70 |

## 2. The format

**An explainer is 60 to 300 seconds long, says one idea, and is built from beats.** A beat is one screen and the sentences spoken over it. Every explainer has these beats in this order:

| Beat | Holds | Template |
|---|---|---|
| Hook | The question the viewer already has | `title` |
| The idea | The answer in one sentence, typed on screen as it is said | `statement` |
| Mechanism | How it works, one step per sentence, two to six steps | `map`, `diagram`, `process` |
| Limits | What it does not do, and what is built, designed or not built | `comparison` |
| Why it matters | The consequence for the viewer, in one or two sentences | `statement`, `quote` |
| Close | Where the detail is: a document path or public link | `end_card` |

A long explainer repeats the mechanism and limits beats for a second step of the idea; it never adds a second idea. A topic that needs two ideas is two explainers.

**Narration is written for the ear.** Sentences of 6 to 18 words, one clause where possible, active voice, no parentheses, no acronym that has not been said in full first. Each sentence is one caption cue: at most two lines of 42 characters and at most 20 characters per second ([Netflix timed-text guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide)). Speech runs at 120 to 175 words per minute; conversational speech is about 150 ([Murphy et al. 2022](https://doi.org/10.1002/acp.3899)).

**Every claim has a source.** The script lists its sources (a path in goatcore, goatdocs or goatstuff, or a public URL) and each beat names the ones it rests on. Status words are those of the repositories: built, measured, designed, not built. An explainer never says more than its sources do.

## 3. The design system for video

Video reuses the house design system ([`docs/design-system/`](../design-system/README.md)); it adds no colour, face or brand. What changes for video is listed here.

**Colour: the dark mode, only.** A video cannot follow the viewer's colour-scheme preference, so it uses the default dark tactical mode.

| Role | Token | Value |
|---|---|---|
| Background | `--c-ink-0` | `#06090a` |
| Panel (a site, a group) | `--c-ink-2` | `#11171a` |
| Card (a box in a diagram) | `--c-ink-3` | `#161e22` |
| Rule, border | `--c-line-2`, `--c-line-3` | `#3a474e`, `#4e5d66` |
| Headline text | `--c-fog-0` | `#e8ece9` |
| Body text | `--c-fog-1` | `#b9c2bd` |
| Labels, muted | `--c-fog-2` | `#8a958f` |
| A cut or idle thing | `--c-fog-3` | `#5d6661` |
| Live, active, the thing to look at | `--c-green-hi` | `#34d97e` |
| Cursor, link text | `--c-green-flare` | `#6cf5a8` |

State is shown by pattern and grey, never red: a live link is a solid green line, a cut link is a dashed grey line. This follows the house rule for figures of forces and units (splash-page skill, §6).

**Type: Geist and Geist Mono** (SIL Open Font License 1.1), installed user-locally on the rendering machine; the face is baked into the pixels, so the viewer needs nothing. Four sizes and no others:

| Size | Manim `font_size` | Height of "Hxg" at 720p | Use |
|---|---|---|---|
| display | 64 | 76 px | the title |
| h1 | 48 | 57 px | the one-sentence idea, a quote |
| body | 36 | 43 px | items, notes, end-card lines |
| label | 28 | 33 px | Geist Mono uppercase: headings, site and node labels |

Sentence case everywhere except mono labels. No emoji, no exclamation marks, no italic.

**Motion.** The house UI motion tokens (90 to 240 ms) are too fast for a viewer following a narration, so video has its own, on the same curve:

| Token | Duration | Use |
|---|---|---|
| `fast` | 0.3 s | a cursor, a heading |
| `base` | 0.6 s | an item or row entering |
| `slow` | 1.0 s | a diagram step: a link drawn, cut, or a data pulse crossing it |
| `crossfade` | 0.4 s | between beats; the only transition |

Easing is the house `cubic-bezier(0.2, 0, 0.2, 1)`. No bounce, spring, overshoot, zoom or camera move. Nothing moves that the narration is not talking about.

**Layout.** 1920×1080 at 30 frames per second. Content stays inside a safe area 12.4 by 5.8 Manim units (1674×783 px), left-aligned at 1.2 units from the left edge; the bottom 230 px is reserved for captions.

**The cursor marks the narrator.** In the diagram beats a green-flare block cursor follows the last word of the title and of each typed statement, saying "the narrator is pointing here".

**Scene templates.** A beat names a template and gives its parameters in `script.yaml`; most explainers need no scene code. Each template reveals one element per caption cue, so picture and words stay in step.

| Template | Shows | Parameters |
|---|---|---|
| `title` | mono eyebrow, title, one-line subtitle, cursor | `title`, `sub`, `eyebrow` |
| `statement` | one sentence typed letter by letter, cursor, optional mono note | `text`, `note` |
| `map` | sites (panels), machines (nodes), links; per cue: `show`, `cut`, `restore`, `pulse`, `highlight`, `dim`, `note` | `sites`, `nodes`, `links`, `steps`, `heading` |
| `diagram` | boxes and labelled arrows built step by step (the `map` engine with `kind: box` nodes) | as `map` |
| `process` | numbered steps; the current one in accent, earlier ones muted | `steps`, `heading` |
| `comparison` | two columns under mono headings, left items then right, one per cue | `left`, `right`, `heading` |
| `quote` | one sentence with its source in mono, behind an accent rule | `text`, `source` |
| `end_card` | `goat`, where to read more, a public link | `title`, `lines`, `url` |
| `custom` | anything else, as `beat_<id>` in `scene.py`, built from the same tokens | free |

**On-screen text.** The screen holds labels and the one sentence of the idea; the narration carries the explanation. At most 12 words on screen outside captions at any moment, except the statement beat. Every word on screen is drawn with the house sizes; the scene code has no other way to draw text, and the checker refuses a scene that tries.

**Captions, always.** Every explainer ships two caption forms: burned into the video (open captions, which satisfy WCAG 1.2.2 by technique G93, [W3C](https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html)) and a WebVTT file beside it for players that show closed captions. Captions are Geist on the background colour, centred in the bottom band. They are generated from the script, so they are word for word what is said.

**Accessibility.** No more than three flashes in any one second (WCAG 2.3.1, [W3C](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)); in practice nothing flashes at all. Every explainer also ships a still version for viewers who cannot or prefer not to watch motion: one 720p frame per beat with the words spoken over it, as a Markdown page.

## 4. The host and the cast

**The narrator is a voice; the cast is two canonical characters, the inchworm and a futuristic goat.** They are shared by goat and foremain explainers. Both live in one motif: old-school engineer meets future engineer. The simple workshop habit, fixing the small thing where it sits, is what makes the future machine fast.

| Character | Who it is | Always has |
|---|---|---|
| The goat | the hero of goat explainers: confident, capable, a little mischievous; it builds at speed | a graphite suit with mint and cyan edge lines, light along its horn ridges, hooves with a mint glow, a brass compass on a cord, a weathered leather field notebook |
| The inchworm | the fixer: it finds the one small fault and fixes it where it sits | the translucent spring-green body of the foremain inchworm, brass goggles that become a cyan display, a pencil behind one antenna, a worn leather tool belt, a mint circuit line along its back that lights when it fixes something |
| The foreman (candidate, foremain) | an original grey-bearded site foreman who runs the job: steady, unhurried, the one who says when work is done | a green hi-vis vest with white reflective bands over a dark work shirt with rolled sleeves, round wire glasses, a short grey beard, a white enamel mug, work boots; drawn as a flat ink-and-colour illustration on cream, where the inchworm and the goat are rendered in 3D |

Rules for the cast:

1. **Characters are generated, never drawn in code.** Character shots come from Google Flow through `flowgen`, on the operator's subscription, from a reference image first and then image to video. Manim draws the diagrams and the words; a character shot is a clip placed in a beat.
2. **One idea still leads.** A character beat carries the narration's step or its consequence; it never adds a joke or a second idea.
3. **No goat concept is a joke.** Neither character parodies or makes light of any goat core concept.
4. **Private explainers send nothing to Flow.** A private explainer uses only character shots generated for public use, whose prompts name nothing of a deployment; its script, audio and frames stay local (§7).

The foreman is a candidate for foremain explainers beside the inchworm; his reference is his first sheet, made in Flow for the foremain audit (front, three-quarter, side and seated with the mug), with a second sheet in black work trousers and a brighter vest as the alternative. No shot of him is made until the operator asks.

The character sheets, the motif rules (silhouettes, materials, palette, lighting, motion, do and don't) and the prompt packs that reproduce each character are designed; they land in their own pull request beside the explainer skill.

## 5. Toolchain

Everything runs on our own machines, installed user-locally by one script, pinned by version and checksum. No account, key, metered service or spend.

| Stage | Tool | Licence | Why this one |
|---|---|---|---|
| Animation | [Manim Community Edition](https://www.manim.community/) 0.22.1 | MIT | Scenes are Python, which a model writes well and a reviewer can read; renders headless from the command line; built for explanatory animation |
| Narration | [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) v1.0 weights through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) 0.6.1 | weights Apache-2.0, runtime MIT; phonemes by espeak-ng, GPL-3.0-or-later | Runs on a CPU at about real time, entirely offline; one voice file for 54 voices, and the voice and its weights carry one clear licence |
| Assembly | [FFmpeg](https://ffmpeg.org/) 9.1 from conda-forge | GPL build (libx264, libass) | Mux, burn captions with libass, encode H.264, extract stills |
| Type | [Geist and Geist Mono](https://github.com/vercel/geist-font) 1.9.2 | OFL-1.1 | The house faces |
| Environment | [micromamba](https://mamba.readthedocs.io/) 2.10 and conda-forge | BSD-3-Clause; packages under their own licences | Manim's Cairo and Pango bindings have no Linux wheels on PyPI; conda-forge ships them prebuilt, so nothing is installed system-wide |

The GPL parts (FFmpeg, espeak-ng) are run, not distributed; the explainers they produce carry no GPL obligation.

**Not chosen.**

| Tool | Licence | Why not |
|---|---|---|
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | MIT | Renders through a browser editor; last stable release 3.17.2 in December 2024 |
| [Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) | Remotion License | A for-profit organisation of more than three people needs a paid company licence; ruled out by the no-spend rule |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | engine GPL-3.0-or-later; each voice its own licence | A good second choice for private work. Each voice's licence runs back through the voices it was trained from, and the common `lessac` base excludes commercial use ([LICENSING.md](https://raw.githubusercontent.com/OHF-Voice/piper1-gpl/main/docs/LICENSING.md)); Kokoro has one licence for all its voices |
| Hosted TTS | metered | Ruled out by the no-metered-API rule. Character shots are the one generated part, from Flow on a subscription (§4); never for script, narration or diagrams |

**The house voice** is Kokoro `af_heart`, the one voice with an overall grade of A in Kokoro's [voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md), at speed 0.8. On the first explainer that measured 132 to 160 words per minute across its beats. Speed does not scale the rate linearly (0.85 gave 171 words per minute), so a change of speed is checked by the rate check, not computed. A different voice is chosen by listening to the whole explainer and recorded in `script.yaml`.

**Pronunciation.** `script.yaml` carries a `pronounce` map (for example `goatnet: goat net`). The voice reads the spelling; the captions keep the written word.

## 6. The pipeline

One command per stage, run in the explainer's directory:

```
explainer.py voice    <dir>   one Kokoro call per caption cue -> build/narration.wav, build/timing.json, <slug>.vtt
explainer.py render   <dir>   Manim renders scene.py (or the template-only default) against timing.json -> build/video.mp4
explainer.py assemble <dir>   FFmpeg muxes the narration, burns the captions -> <slug>.mp4; extracts stills/
explainer.py check    <dir>   every machine check in §8
```

**The narration drives the clock.** Each caption cue is synthesised on its own, so its start and end are exact, not estimated. A beat lasts as long as its narration plus fixed pauses (0.5 s before the first cue, 0.3 s between cues, 0.7 s after the last). The scene reads those times and starts each reveal on its cue; it reads the renderer's frame clock, so the picture ends within one frame of the sound.

Measured on the prototype, a 95.8-second explainer with 19 caption cues, on a 16-core x86 machine without a GPU (2026-12-05):

| Stage | Wall time |
|---|---|
| `voice`, 19 cues, all cores | 54 s |
| `render`, 1080p30 | 30 s |
| `assemble`, H.264 CRF 26 with captions | 30 s |
| File size | 2.2 MB |

Voice synthesis takes every core unless limited; the tool caps it at 4 threads (`EXPLAINER_THREADS`) so a shared machine stays usable, and a long explainer is voiced on an idle machine.

A draft render at 480p15 (`--quality l`) takes 10 seconds and is the probe for layout before the full render.

## 7. Public and private explainers

| | Public | Private |
|---|---|---|
| Audience | anyone | not for an open audience |
| Lives in | goatdocs `docs/explainers/<slug>/` | goatprivate `docs/explainers/<slug>/` |
| Skill | goatdocs `.claude/skills/explainer/` | goatprivate `.claude/skills/explainer-private/`, which runs the public tool with `--private` and adds the rules below |
| Script, audio, renders | committed in the open; the rendered file in the repository below 25 MB, a release asset above | committed in goatprivate only, or kept in its storage |
| Identifiers | no deployment identifier: the leak gate and the tool's own check | anything the repository may hold |
| Narration | local Kokoro | local Kokoro only; never a hosted voice |
| Network during the build | not needed | refused: `--private` re-runs every stage in a new network namespace with no interface up (`unshare -rn`) where the kernel allows it |
| Where it is shown | anywhere | on our machines and in goatprivate; never uploaded to a video site, an artifact page or any third-party service |

`--private` also refuses to run on a directory whose repository is a public `USAREUR-AF` repository, and refuses a script whose `audience` is not `private`. A public explainer refuses to cite goatprivate.

## 8. Review before it is shown

An explainer is shown only after every check passes. The machine checks run in `explainer.py check` and exit non-zero on any failure.

| Check | How | Who |
|---|---|---|
| One idea | `idea` is one sentence; the statement beat says it | script, then a person |
| Shape | title first, a statement beat, end card last | script |
| Length | inside the script's target, and inside 60 to 300 s | script |
| Sourced | every beat other than title and end card cites a source; every path resolves in its repository | script |
| Speaking rate | 120 to 175 words per minute in every beat | script |
| Captions match audio | the WebVTT cues are the script's sentences word for word, each synthesised from its own text | script |
| Caption form | at most 2 lines of 42 characters, at most 20 characters per second | script |
| Picture and sound in step | video and narration lengths within 0.25 s | script |
| No flashing | no second with more than three opposing changes of 10% in mean frame luminance (WCAG 2.3.1, general flash) | script |
| Legible at 720p | words are drawn only through the house sizes; the 720p stills are read by a person or a model, every frame | script, then a person |
| No deployment identifier | no address outside the documentation ranges, no domain outside `example.*` and public hosts; the leak gate on the pull request | script, then CI |
| Read against the idea | the script read aloud against its one sentence: does every beat serve it, is anything claimed beyond its sources | a person |

## 9. Where things live

| Path | What |
|---|---|
| `docs/design/explainer-video.md` | this design |
| `.claude/skills/explainer/SKILL.md` | the method, for a person or their agent |
| `.claude/skills/explainer/references/` | writing the script, the scene templates, the review |
| `.claude/skills/explainer/tool/` | `setup.sh`, `explainer.py`, `goatvid.py` (the templates and tokens) |
| `docs/explainers/<slug>/` | one explainer: `script.yaml`, optional `scene.py`, `<slug>.mp4`, `<slug>.vtt`, `stills/` |
| goatprivate `.claude/skills/explainer-private/` | the private rules, calling the public tool |
