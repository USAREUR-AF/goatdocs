"""Build and check a goat explainer video from its directory.

    explainer.py voice    <dir>   narration per caption cue (Kokoro, local), timing, captions
    explainer.py render   <dir>   Manim render of scene.py (or the default template scene)
    explainer.py assemble <dir>   mux narration, burn captions, write <slug>.mp4/.vtt and stills
    explainer.py check    <dir>   every check in references/review.md that a machine can run
    explainer.py all      <dir>   the four in order
    explainer.py new      <dir> --slug <slug> --title <title>   lay down a starting script.yaml

Add --private for an explainer that is not for an open audience (goatprivate): the tool then
refuses a directory in a public repository and re-runs itself with no network (unshare -rn)
where the kernel allows it.

Run with the env setup.sh made:  ~/.local/share/goat-explainer/env/bin/python -I explainer.py ...
Design: goatdocs docs/design/explainer-video.md.
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import textwrap

import yaml

HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path(os.environ.get("GOAT_EXPLAINER_HOME", pathlib.Path.home() / ".local/share/goat-explainer"))
ENV = HOME / "env" / "bin"
MODELS = HOME / "models"
FONTS = pathlib.Path.home() / ".local/share/fonts/goat-explainer"

SR = 24000
LEAD, GAP, TAIL = 0.5, 0.3, 0.7      # seconds of silence: before a beat's first cue, between cues, after the last
LINE_MAX, LINES_MAX, CPS_MAX = 42, 2, 20.0
WPM = (120, 175)
THREADS = int(os.environ.get("EXPLAINER_THREADS", "4"))  # voice synthesis threads; raise on an idle machine
FORMAT = (60, 300)                   # every explainer is 1 to 5 minutes; script.yaml target narrows it


def die(msg):
    sys.exit(f"explainer: {msg}")


def load(d: pathlib.Path):
    p = d / "script.yaml"
    if not p.exists():
        die(f"{p} not found; start one with: explainer.py new {d} --slug <slug> --title <title>")
    s = yaml.safe_load(p.read_text())
    for key in ("slug", "title", "audience", "idea", "target", "voice", "beats", "sources"):
        if key not in s:
            die(f"script.yaml has no {key!r}")
    for b in s["beats"]:
        if not isinstance(b.get("id"), str):  # YAML reads off/on/yes/no as booleans
            die(f"beat id {b.get('id')!r} is not a string; quote it or pick another word")
    return s


def cues_of(beat):
    say = beat.get("say", [])
    return [say] if isinstance(say, str) else list(say)


def ff(*args):
    subprocess.run([str(ENV / "ffmpeg"), "-v", "error", "-y", *args], check=True)


def ffprobe_duration(p):
    out = subprocess.run([str(ENV / "ffprobe"), "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


# ----------------------------------------------------------------------------- private mode
def guard_private(d: pathlib.Path, private: bool, s=None):
    remote = subprocess.run(["git", "-C", str(d), "remote", "get-url", "origin"],
                            capture_output=True, text=True).stdout.strip()
    public = "usareur-af/" in remote.lower()
    if s is not None and private != (s["audience"] == "private"):
        die(f"script.yaml says audience {s['audience']!r}; run with{'' if s['audience'] == 'private' else 'out'} --private")
    if private and public:
        die(f"--private explainer in a public repository ({remote}); it belongs in goatprivate")
    if not private and not public and s is not None and s["audience"] == "public":
        print(f"explainer: note: a public explainer outside a public repository ({remote or 'no remote'})")


def go_offline(argv):
    """A private build runs with no network at all: re-run this command inside a new user and
    network namespace, where the only interface is a loopback that is down."""
    if os.environ.get("EXPLAINER_OFFLINE") == "1":
        return
    if subprocess.run(["unshare", "-rn", "true"], capture_output=True).returncode != 0:
        print("explainer: note: this kernel refuses unprivileged network namespaces; the private "
              "build reads local files only and opens no connection itself")
        os.environ["EXPLAINER_OFFLINE"] = "0"
        return
    os.environ["EXPLAINER_OFFLINE"] = "1"
    os.execvp("unshare", ["unshare", "-rn", sys.executable, "-I", str(pathlib.Path(__file__).resolve()), *argv])


# ----------------------------------------------------------------------------- voice
def voice(d, private):
    s = load(d)
    guard_private(d, private, s)
    if private:
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    build = d / "build"
    (build / "cues").mkdir(parents=True, exist_ok=True)
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro
    import onnxruntime as ort
    opts = ort.SessionOptions()  # a shared machine: Kokoro takes every core unless told otherwise
    opts.intra_op_num_threads = THREADS
    opts.inter_op_num_threads = 1
    k = Kokoro.from_session(ort.InferenceSession(str(MODELS / "kokoro-v1.0.onnx"), opts,
                                                 providers=["CPUExecutionProvider"]),
                            str(MODELS / "voices-v1.0.bin"))
    speed = float(s.get("speed", 1.0))
    lang = s.get("lang", "en-us")
    pron = s.get("pronounce", {})  # word -> how to say it; captions keep the written word

    def say_as(text):
        for w, sp in pron.items():
            text = re.sub(rf"\b{re.escape(w)}\b", sp, text)
        return text

    timing, audio, t = {"beats": []}, [], 0.0
    for beat in s["beats"]:
        bt = {"id": beat["id"], "start": round(t, 3), "cues": []}
        rel = LEAD
        audio.append(np.zeros(int(LEAD * SR), dtype=np.float32))
        for i, text in enumerate(cues_of(beat)):
            h = hashlib.sha256(f"{s['voice']}|{speed}|{lang}|{say_as(text)}".encode()).hexdigest()[:16]
            wav = build / "cues" / f"{h}.wav"
            if not wav.exists():
                samples, sr = k.create(say_as(text), voice=s["voice"], speed=speed, lang=lang)
                assert sr == SR, sr
                sf.write(wav, samples, SR)
            samples, _ = sf.read(wav, dtype="float32")
            dur = len(samples) / SR
            bt["cues"].append({"text": text, "start": round(rel, 3), "end": round(rel + dur, 3)})
            audio.append(samples)
            rel += dur
            if i < len(cues_of(beat)) - 1:
                audio.append(np.zeros(int(GAP * SR), dtype=np.float32))
                rel += GAP
        hold = float(beat.get("hold", 0))
        audio.append(np.zeros(int((TAIL + hold) * SR), dtype=np.float32))
        rel += TAIL + hold
        bt["dur"] = round(rel, 3)
        timing["beats"].append(bt)
        t += rel
    pcm = np.concatenate(audio)
    timing["total"] = round(len(pcm) / SR, 3)
    sf.write(build / "narration.wav", pcm, SR)
    (build / "timing.json").write_text(json.dumps(timing, indent=1))
    (d / f"{s['slug']}.vtt").write_text(vtt(timing))
    print(f"voice: {len(timing['beats'])} beats, {timing['total']:.1f} s -> {build/'narration.wav'}")


def wrap_cue(text):
    lines = textwrap.wrap(text, LINE_MAX)
    if len(lines) == 2 or len(lines) == 1:
        return lines
    return lines  # check() reports a cue over two lines; split it in script.yaml


def ts(x):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def vtt(timing):
    out = ["WEBVTT", ""]
    n = 0
    for bt in timing["beats"]:
        for c in bt["cues"]:
            n += 1
            out += [str(n), f"{ts(bt['start'] + c['start'])} --> {ts(bt['start'] + c['end'])}",
                    *wrap_cue(c["text"]), ""]
    return "\n".join(out)


# ----------------------------------------------------------------------------- render
def render(d, private, quality="h"):
    s = load(d)
    guard_private(d, private, s)
    if not (d / "build" / "timing.json").exists():
        die("no build/timing.json; run voice first")
    scene = d / "scene.py"
    if not scene.exists():
        scene = d / "build" / "scene_default.py"
        scene.write_text("from goatvid import *\n\n\nclass Explainer(GoatScene):\n    pass\n")
    env = dict(os.environ, EXPLAINER_DIR=str(d), PYTHONPATH=str(HERE),
               FONTCONFIG_FILE=os.environ.get("FONTCONFIG_FILE", ""))
    if not env["FONTCONFIG_FILE"]:
        env.pop("FONTCONFIG_FILE")
    media = d / "build" / "media"
    cmd = [str(ENV / "manim"), f"-q{quality}", *(["--frame_rate", "30"] if quality == "h" else []),
           "--disable_caching",
           "--media_dir", str(media), str(scene), "Explainer"]
    subprocess.run(cmd, check=True, env=env, cwd=str(d))
    out = next(media.rglob("Explainer.mp4"))
    shutil.copy(out, d / "build" / "video.mp4")
    print(f"render: {d/'build'/'video.mp4'} ({ffprobe_duration(out):.1f} s)")


# ----------------------------------------------------------------------------- assemble
CAPTION_STYLE = ("FontName=Geist,FontSize=15,PrimaryColour=&H00E9ECE8,BackColour=&H600A0906,"
                 "OutlineColour=&H600A0906,BorderStyle=3,Outline=6,Shadow=0,MarginV=22,Alignment=2")


def assemble(d, private):
    s = load(d)
    guard_private(d, private, s)
    b = d / "build"
    slug = s["slug"]
    vt = d / f"{slug}.vtt"
    ff("-i", str(b / "video.mp4"), "-i", str(b / "narration.wav"),
       "-vf", f"subtitles={vt}:fontsdir={FONTS}:force_style='{CAPTION_STYLE}'",
       "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-tune", "animation",
       "-pix_fmt", "yuv420p", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "96k", "-shortest", str(d / f"{slug}.mp4"))
    stills(d, s)
    print(f"assemble: {d/(slug + '.mp4')} {os.path.getsize(d/(slug + '.mp4'))/1e6:.1f} MB, "
          f"{d/(slug + '.vtt')}, stills in {d/'stills'}")


def stills(d, s):
    """The reduced-motion version: the last settled frame of each beat at 720p, with its words."""
    timing = json.loads((d / "build" / "timing.json").read_text())
    out = d / "stills"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    md = [f"# {s['title']}", "", f"{s['idea']}", "",
          "The still version of the explainer: one frame per beat and the words spoken over it.", ""]
    for i, bt in enumerate(timing["beats"], 1):
        at = bt["start"] + bt["dur"] - 0.15
        name = f"{i:02d}-{bt['id']}.png"
        ff("-ss", f"{at:.3f}", "-i", str(d / "build" / "video.mp4"), "-frames:v", "1",
           "-vf", "scale=1280:720", str(out / name))
        md += [f"## {i}. {bt['id']}", "", f"![{bt['id']}]({name})", "",
               " ".join(c["text"] for c in bt["cues"]), ""]
    (out / "README.md").write_text("\n".join(md))


# ----------------------------------------------------------------------------- check
DOC_NETS = ("192.0.2.", "198.51.100.", "203.0.113.", "100.127.")
ALLOWED_DOMAINS = re.compile(r"(^|\.)(example\.(org|com|net|test)|github\.com|github\.io|w3\.org|doi\.org)$")


def check(d, private):
    s = load(d)
    guard_private(d, private, s)
    b = d / "build"
    slug = s["slug"]
    results = []

    def r(name, ok, detail):
        results.append((name, "ok" if ok else "FAIL", detail))

    # 1. the script states one idea and is shaped like the format
    templates = [bt.get("template") for bt in s["beats"]]
    r("one idea", bool(s["idea"]) and s["idea"].count(". ") == 0,
      "script.yaml idea is one sentence" if s["idea"] else "no idea")
    r("shape", templates[0] in ("title", "character") and templates[-1] == "end_card" and "statement" in templates,
      f"title or character first, a statement beat, end_card last: {templates}")
    lo, hi = s["target"]
    timing = json.loads((b / "timing.json").read_text())
    total = timing["total"]
    r("length", FORMAT[0] <= lo <= total <= hi <= FORMAT[1], f"{total:.1f} s, target {lo}-{hi} s")

    # 2. every beat that states something cites a source, and every source resolves
    srcs = s["sources"]
    missing = [bt["id"] for bt in s["beats"]
               if bt.get("template") not in ("title", "end_card") and not bt.get("sources")]
    r("sourced", not missing, f"beats without sources: {missing}" if missing else "every claim beat cites")
    bad = []
    for key, src in srcs.items():
        ref = src["ref"]
        if ref.startswith("https://"):
            continue
        repo, _, path = ref.partition(":")
        if private is False and repo == "goatprivate":
            bad.append(f"{key}: a public explainer cites goatprivate")
            continue
        root = _sibling(d, repo)
        if root is None:
            bad.append(f"{key}: no checkout of {repo} beside this one to resolve {path}")
        elif not (root / path.split("#")[0]).exists():
            bad.append(f"{key}: {ref} does not exist")
    undefined = sorted({x for bt in s["beats"] for x in bt.get("sources", [])} - set(srcs))
    bad += [f"{u}: cited, not in sources" for u in undefined]
    r("sources resolve", not bad, "; ".join(bad) or f"{len(srcs)} sources")

    # 3. speaking rate per beat
    slow = []
    for bt in timing["beats"]:
        words = sum(len(c["text"].split()) for c in bt["cues"])
        spoken = sum(c["end"] - c["start"] for c in bt["cues"])
        if spoken > 0:
            wpm = 60 * words / spoken
            if not WPM[0] <= wpm <= WPM[1]:
                slow.append(f"{bt['id']} {wpm:.0f}")
    r("speaking rate", not slow, f"outside {WPM[0]}-{WPM[1]} wpm: {slow}" if slow else f"{WPM[0]}-{WPM[1]} wpm")

    # 4. captions match the narration and are readable
    cues = parse_vtt((d / f"{slug}.vtt").read_text())
    said = [c for bt in s["beats"] for c in cues_of(bt)]
    r("captions = script", [" ".join(c["lines"]) for c in cues] == said,
      f"{len(cues)} cues, word for word the script")
    long_ = [c["n"] for c in cues if len(c["lines"]) > LINES_MAX or any(len(l) > LINE_MAX for l in c["lines"])]
    fast = [f"{c['n']}:{len(' '.join(c['lines'])) / (c['end'] - c['start']):.0f}" for c in cues
            if len(" ".join(c["lines"])) / (c["end"] - c["start"]) > CPS_MAX]
    r("caption lines", not long_, f"cues over {LINES_MAX}x{LINE_MAX}: {long_}" if long_ else f"<= {LINES_MAX} lines of {LINE_MAX}")
    r("caption speed", not fast, f"cues over {CPS_MAX:.0f} cps: {fast}" if fast else f"<= {CPS_MAX:.0f} characters per second")

    # 5. the rendered file: duration, picture, flashing
    mp4 = d / f"{slug}.mp4"
    if mp4.exists():
        vd = ffprobe_duration(mp4)
        r("av sync", abs(vd - total) < 0.25, f"video {vd:.2f} s, narration {total:.2f} s")
        n, worst = flashes(mp4)
        r("no flashing", n == 0, f"seconds with more than 3 flashes: {n}; most in one second: {worst}")
        size = os.path.getsize(mp4) / 1e6
        r("file size", size <= 25, f"{size:.1f} MB (over 25 MB goes to a release asset)")
    else:
        r("rendered", False, f"{mp4} not built")

    # 6. words on screen come only from T(), so every size is a house size legible at 720p
    scene = d / "scene.py"
    if scene.exists():
        raw = re.findall(r"\b(?:Text|MarkupText|Tex|MathTex)\(", scene.read_text())
        r("text sizes", not raw, "scene.py writes text only with T()" if not raw else f"bare {raw} in scene.py")

    # 7. nothing of a real deployment in what is said or shown
    text = (d / "script.yaml").read_text() + (d / f"{slug}.vtt").read_text()
    hits = [ip for ip in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text) if not ip.startswith(DOC_NETS)]
    hosts = [h for h in re.findall(r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b", text.lower())
             if not ALLOWED_DOMAINS.search(h) and not re.search(r"\.(md|yaml|yml|py|html|json|toml|webp|png|jpg|svg|mp4|vtt)$", h)]
    if private:
        r("identifiers", True, "private explainer: the leak gate does not apply; never publish it")
    else:
        r("identifiers", not hits and not hosts, f"addresses {hits} hosts {hosts}" if hits or hosts
          else "documentation addresses and example domains only")

    w = max(len(x[0]) for x in results)
    for name, st, detail in results:
        print(f"{st:4}  {name:<{w}}  {detail}")
    (b / "check.json").write_text(json.dumps([dict(check=a, result=b_, detail=c) for a, b_, c in results], indent=1))
    if any(st == "FAIL" for _, st, _ in results):
        sys.exit(1)


def _sibling(d, repo):
    """A checkout of <repo> beside the one holding d: in the same folder, or in a folder beside
    it (the layout <root>/<org>/<repo>, with any org)."""
    top = subprocess.run(["git", "-C", str(d), "rev-parse", "--show-toplevel"], capture_output=True,
                         text=True).stdout.strip()
    if not top:
        return None
    remote = subprocess.run(["git", "-C", top, "remote", "get-url", "origin"], capture_output=True,
                            text=True).stdout.strip()
    if re.search(rf"/{re.escape(repo)}(\.git)?$", remote):
        return pathlib.Path(top)
    # a worktree's folder has any name; its siblings sit beside the main checkout
    common = subprocess.run(["git", "-C", top, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True).stdout.strip()
    top = pathlib.Path(common).parent if common else pathlib.Path(top)
    for cand in [top.parent / repo, *sorted(top.parent.parent.glob(f"*/{repo}"))]:
        if (cand / ".git").exists():
            return cand
    return None


def parse_vtt(text):
    cues = []
    for block in text.strip().split("\n\n")[1:]:
        lines = block.splitlines()
        i = next(k for k, l in enumerate(lines) if "-->" in l)
        a, _, b = lines[i].partition(" --> ")
        sec = lambda x: sum(float(p) * m for p, m in zip(x.split(":"), (3600, 60, 1)))
        cues.append({"n": lines[0] if i else len(cues) + 1, "start": sec(a), "end": sec(b), "lines": lines[i + 1:]})
    return cues


def flashes(mp4):
    """WCAG 2.3.1 general flash, approximated on mean frame luminance: a flash is a pair of opposing
    changes of at least 10% of full scale. Returns (seconds with more than 3 flashes, worst count)."""
    out = subprocess.run([str(ENV / "ffprobe"), "-v", "error", "-f", "lavfi",
                          "-i", f"movie={mp4},signalstats", "-show_entries",
                          "frame=pts_time:frame_tags=lavfi.signalstats.YAVG", "-of", "csv=p=0"],
                         capture_output=True, text=True, check=True).stdout
    pts, ys = [], []
    for line in out.splitlines():
        parts = line.split(",")
        if len(parts) == 2 and parts[1]:
            pts.append(float(parts[0]))
            ys.append(float(parts[1]))
    changes = []  # (time, sign)
    ref = ys[0] if ys else 0
    for t, y in zip(pts, ys):
        if abs(y - ref) >= 25.5:
            changes.append((t, 1 if y > ref else -1))
            ref = y
    flashes_at = [changes[i][0] for i in range(1, len(changes)) if changes[i][1] != changes[i - 1][1]]
    bad, worst = 0, 0
    for t in flashes_at:
        n = sum(1 for u in flashes_at if t <= u < t + 1)
        worst = max(worst, n)
        bad += n > 3
    return bad, worst


# ----------------------------------------------------------------------------- new
NEW = """\
slug: {slug}
title: {title}
audience: {audience}         # public (goatdocs) | private (goatprivate)
idea: <the one sentence this explainer exists to say>
target: [90, 150]            # seconds; within 60-300
voice: af_heart              # the house voice; another only by listening to the whole explainer
speed: 0.8
sources:
  s1: {{title: <what it is>, ref: "goatcore:docs/design/<file>.md"}}
beats:
  - id: hook
    template: title
    params: {{title: "{title}", sub: <the question the viewer already has>}}
    say: ["<the question, in the viewer's words>"]
  - id: idea
    template: statement
    params: {{text: <the idea in one sentence>}}
    say: ["<the idea, said>"]
    sources: [s1]
  - id: close
    template: end_card
    params: {{title: goat, lines: [<where to read more>], url: <public link>}}
    say: ["<one line that sends the viewer somewhere>"]
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["voice", "render", "assemble", "check", "all", "new"])
    ap.add_argument("dir", type=pathlib.Path)
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--quality", default="h", choices=["l", "m", "h"], help="l 480p15 for drafts, m 720p30, h 1080p30 (the default, for the file that ships)")
    ap.add_argument("--slug")
    ap.add_argument("--title")
    a = ap.parse_args()
    d = a.dir.resolve()
    if a.private and a.step != "new":
        go_offline(sys.argv[1:])
    if a.step == "new":
        d.mkdir(parents=True, exist_ok=True)
        if (d / "script.yaml").exists():
            die(f"{d/'script.yaml'} exists")
        (d / "script.yaml").write_text(NEW.format(slug=a.slug or d.name, title=a.title or d.name,
                                                  audience="private" if a.private else "public"))
        (d / ".gitignore").write_text("build/\n")
        print(f"new: {d/'script.yaml'}")
        return
    steps = ["voice", "render", "assemble", "check"] if a.step == "all" else [a.step]
    for st in steps:
        if st == "render":
            render(d, a.private, a.quality)
        else:
            globals()[st](d, a.private)


if __name__ == "__main__":
    main()
