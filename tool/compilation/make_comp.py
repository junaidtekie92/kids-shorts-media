"""Build one full-length (landscape 1920x1080) compilation from existing Shorts.

usage: python3 tool/compilation/make_comp.py COMP_ID
Reads the plan from comps.json, writes videos/COMP_ID.mp4 and prints JSON with
duration, size and YouTube chapters (for the description).
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "tool", "compilation")
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "26", "-r", "30", "-pix_fmt", "yuv420p",
       "-tune", "animation", "-c:a", "aac", "-b:a", "96k", "-ac", "2", "-ar", "44100"]


def run(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def cards(comp, tmp):
    from playwright.sync_api import sync_playwright
    page = os.path.join(HERE, "page.html")
    q = {"t": comp["intro_title"], "s": comp["intro_sub"], "rt": comp["side_title"], "rs": comp["side_sub"],
         "ot": comp.get("outro_title", "Great Job!"), "os": comp["outro_sub"]}
    from urllib.parse import urlencode
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1.5)
        for m in ["frame", "intro", "outro"]:
            pg.goto("file://" + page + "?" + urlencode({"m": m, **q}))
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(tmp, m + ".png"))
        b.close()


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    cid = sys.argv[1]
    comp = next(c for c in json.load(open(os.path.join(ROOT, "comps.json"))) if c["id"] == cid)
    eps = {e["id"]: e for e in json.load(open(os.path.join(ROOT, "episodes.json")))}
    tmp = tempfile.mkdtemp()
    cards(comp, tmp)
    segs, chapters, t = [], [("0:00", "Intro")], 0.0
    s = os.path.join(tmp, "s000.mp4")
    run(["-framerate", "30", "-i", f"{tmp}/intro.png", "-f", "lavfi", "-i", "sine=f=523:d=0.25,afade=t=out:d=0.25",
         "-f", "lavfi", "-i", "sine=f=784:d=0.6,afade=t=out:st=0.2:d=0.4", "-filter_complex",
         "[0:v]format=yuv420p,loop=-1:1,trim=duration=4,fade=t=in:d=0.4[v];[1][2]concat=n=2:v=0:a=1,adelay=300:all=1,apad=whole_dur=4[a]",
         "-map", "[v]", "-map", "[a]", "-t", "4", *ENC, s])
    segs.append(s); t += dur(s)
    for i, eid in enumerate(comp["clips"], 1):
        src = os.path.join(ROOT, "videos", f"{eid}.mp4")
        s = os.path.join(tmp, f"s{i:03d}.mp4")
        run(["-loop", "1", "-framerate", "30", "-i", f"{tmp}/frame.png", "-i", src, "-filter_complex",
             "[1:v]scale=-2:1080[v];[0:v][v]overlay=(W-w)/2:0:shortest=1,format=yuv420p[o]",
             "-map", "[o]", "-map", "1:a", "-shortest", *ENC, s])
        e = eps[eid]
        label = (f"Count to {e['n']} {e['noun'] if 'noun' in e else ''}".strip() if e["type"] == "count"
                 else e["title"].rstrip("!?"))
        if e["type"] == "count":
            label = e["title"].replace("Let's Count ", f"Count to {e['n']}: ").rstrip("!")
        if any(label == c[1] for c in chapters):
            label += " (part 2)"
        chapters.append((stamp(t), label))
        segs.append(s); t += dur(s)
    s = os.path.join(tmp, f"s{len(segs):03d}.mp4")
    run(["-framerate", "30", "-i", f"{tmp}/outro.png", "-f", "lavfi", "-i", "sine=f=659:d=0.3", "-filter_complex",
         "[0:v]format=yuv420p,loop=-1:1,trim=duration=5,fade=t=out:st=4.2:d=0.8[v];[1]afade=t=out:d=0.3,apad=whole_dur=5[a]",
         "-map", "[v]", "-map", "[a]", "-t", "5", *ENC, s])
    segs.append(s)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{x}'\n" for x in segs))
    out = os.path.join(ROOT, "videos", f"{cid}.mp4")
    part = out[:-4] + ".part.mp4"
    run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", part])
    os.replace(part, out)
    print(json.dumps({"file": out, "seconds": round(dur(out)), "mb": round(os.path.getsize(out) / 1e6, 1),
                      "chapters": "\n".join(f"{a} {b}" for a, b in chapters)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
