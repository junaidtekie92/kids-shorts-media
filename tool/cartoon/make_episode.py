"""Render one voiced cartoon episode (1920x1080, 24 fps) from tool/cartoon/episodes/<ID>.json.

usage: python3 tool/cartoon/make_episode.py ID [--stills]

Needs the free Kokoro voice model (downloaded once to /tmp by this script):
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

Episode JSON:
{ "id", "series", "title", "next" (optional teaser),
  "scenes": [ { "bg": "sky|night|beach|candy|snow|space|forest",
                "cast": [ {"name": "Pebble", "x": 0.3, "enter": "left|right|pop|none", "size": 1.0} ],
                "props": [ {"icon": "1f353", "x": 0.5, "y": 0.62, "size": 0.5} ],
                "lines": [ {"who": "Narrator|<cast name>", "text": "...", "action": "hop|wiggle|spin|none",
                            "show": [ {"icon": "...", "x":..., "y":..., "size":...} ] } ] } ] }
Characters (icon, voice, colour) come from tool/cartoon/series.json.
"""
import json, os, subprocess, sys, tempfile, urllib.request
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "tool", "cartoon")
FPS, W, H = 24, 1280, 720           # rendered at device scale 1.5 -> 1920x1080
SR = 24000
MODEL = "/tmp/kokoro.onnx"
VOICES = "/tmp/voices.bin"
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


def ensure_model():
    for path, name in [(MODEL, "kokoro-v1.0.int8.onnx"), (VOICES, "voices-v1.0.bin")]:
        if not os.path.exists(path):
            urllib.request.urlretrieve(URL + name, path)


def tts(lines, voices, tmp):
    from kokoro_onnx import Kokoro
    k = Kokoro(MODEL, VOICES)
    out = []
    for i, (who, text) in enumerate(lines):
        v = voices.get(who, voices["Narrator"])
        a, sr = k.create(text.replace("<br>", " "), voice=v["voice"], speed=v.get("speed", 0.92), lang="en-us")
        assert sr == SR
        out.append(a.astype(np.float32))
    return out


def music(seconds, seed=1):
    """Very soft music-box loop (C major pentatonic), synthesised — no copyrighted music."""
    rng = np.random.default_rng(seed)
    notes = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
    beat = 0.5
    n = int(seconds / beat) + 1
    t = np.arange(int(beat * SR)) / SR
    env = np.exp(-t * 6)
    seq = []
    melody = [0, 2, 4, 2, 3, 1, 2, 0, 4, 3, 2, 1, 0, 2, 1, 0]
    for i in range(n):
        f = notes[melody[i % len(melody)]]
        tone = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env
        if i % 4 == 0:
            tone += 0.6 * np.sin(2 * np.pi * (f / 4) * t) * np.exp(-t * 2)
        seq.append(tone)
    m = np.concatenate(seq)[: int(seconds * SR)]
    return (m / (np.abs(m).max() + 1e-9) * 0.06).astype(np.float32)


def build_timeline(ep, series, clips):
    TITLE, END = 4.0, 5.0
    t = TITLE
    segs, scenes, k = [], [], 0
    for si, sc in enumerate(ep["scenes"]):
        start = t
        t += 0.8  # time for characters to enter
        for ln in sc["lines"]:
            d = len(clips[k]) / SR
            segs.append({"scene": si, "start": t, "end": t + d + 0.45, "who": ln["who"], "text": ln["text"],
                         "action": ln.get("action", "none"), "show": ln.get("show", []), "audio": k})
            t += d + 0.45
            k += 1
        scenes.append({"start": start, "end": t + 0.3, **sc})
        t += 0.3
    total = t + END
    return {"title": ep["title"], "series": series["name"], "logo": series.get("logo_icon"),
            "next": ep.get("next", ""), "titleDur": TITLE, "endStart": t, "total": total,
            "scenes": scenes, "segs": segs,
            "cast": {c["name"]: c for c in series["characters"]}}, total


def mix(timeline, clips, total, path):
    out = np.zeros(int((total + 0.5) * SR), np.float32)
    for s in timeline["segs"]:
        a = clips[s["audio"]]
        i = int(s["start"] * SR)
        out[i:i + len(a)] += a
    # chime at title and end
    for at in (0.3, timeline["endStart"] + 0.3):
        tt = np.arange(int(1.2 * SR)) / SR
        ch = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3) for f in (523.25, 659.25, 783.99)) * 0.08
        i = int(at * SR)
        out[i:i + len(ch)] += ch.astype(np.float32)
    m = music(len(out) / SR + 1.0)[: len(out)]
    out[: len(m)] += m
    out = out / max(1.0, np.abs(out).max() / 0.89)
    sf.write(path, out, SR)


def render(timeline, total, out, stills=None):
    from playwright.sync_api import sync_playwright
    page = os.path.join(HERE, "stage.html")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1.5)
        pg.goto("file://" + page)
        pg.evaluate("document.fonts.ready")
        pg.evaluate("tl => setup(tl)", timeline)
        pg.wait_for_timeout(300)
        if stills:
            for s in stills:
                pg.evaluate(f"draw({s})")
                pg.screenshot(path=f"{out}_{s:.1f}.png")
        else:
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                                   "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
            for i in range(int(total * FPS)):
                pg.evaluate(f"draw({i / FPS})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
            ff.stdin.close()
            if ff.wait() != 0:
                sys.exit("ffmpeg failed")
        b.close()


def main():
    eid = sys.argv[1]
    ep = json.load(open(os.path.join(HERE, "episodes", f"{eid}.json")))
    series = next(s for s in json.load(open(os.path.join(HERE, "series.json"))) if s["id"] == ep["series"])
    voices = {c["name"]: c for c in series["characters"]}
    voices["Narrator"] = series["narrator"]
    ensure_model()
    tmp = tempfile.mkdtemp()
    lines = [(ln["who"], ln["text"]) for sc in ep["scenes"] for ln in sc["lines"]]
    clips = tts(lines, voices, tmp)
    timeline, total = build_timeline(ep, series, clips)
    if "--stills" in sys.argv:
        picks = [2.0] + [s["start"] + 1.0 for s in timeline["segs"][::4]][:4] + [timeline["endStart"] + 2]
        render(timeline, total, f"/tmp/{eid}", picks)
        print(f"/tmp/{eid}_*.png", round(total), "s")
        return
    wav = os.path.join(tmp, "a.wav")
    mix(timeline, clips, total, wav)
    vid = os.path.join(tmp, "v.mp4")
    render(timeline, total, vid)
    os.makedirs(os.path.join(ROOT, "videos", "cartoons"), exist_ok=True)
    final = os.path.join(ROOT, "videos", "cartoons", f"{eid}.mp4")
    part = final[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", part], check=True)
    os.replace(part, final)
    print(json.dumps({"file": final, "seconds": round(total), "mb": round(os.path.getsize(final) / 1e6, 1)}))


if __name__ == "__main__":
    main()
