#!/usr/bin/env python3
"""Join finished cartoon episodes into one long "marathon" video with chapters.

Usage:
  python3 tool/marathon.py OUT_ID EP_ID [EP_ID ...]
  e.g. python3 tool/marathon.py nova_marathon_01 nova_e01 nova_e02 nova_e03 nova_e04 nova_e05 nova_e06

Reads videos/cartoons/<EP_ID>.mp4 (all made by make_episode.py, so they share
1920x1080, 24 fps, H.264 + AAC 24 kHz mono) and writes videos/cartoons/<OUT_ID>.mp4
with stream copy (no re-encode). Prints YouTube chapter lines built from each
episode's title in tool/cartoon/episodes/<EP_ID>.json.
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "cartoons")
EPS = os.path.join(ROOT, "tool", "cartoon", "episodes")


def duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", path])
    return float(out.strip())


def stamp(sec):
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    out_id, ep_ids = sys.argv[1], sys.argv[2:]
    files = [os.path.join(VID, f"{e}.mp4") for e in ep_ids]
    for f in files:
        if not os.path.exists(f):
            sys.exit(f"missing {f}")
    t, chapters = 0.0, []
    for e, f in zip(ep_ids, files):
        title = json.load(open(os.path.join(EPS, f"{e}.json")))["title"]
        chapters.append(f"{stamp(t)} {title}")
        t += duration(f)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in files:
            lst.write(f"file '{f}'\n")
    out = os.path.join(VID, f"{out_id}.mp4")
    tmp = out[:-4] + ".part.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                           "-i", lst.name, "-c", "copy", "-movflags", "+faststart", tmp])
    os.replace(tmp, out)
    print(f"wrote {out} ({stamp(duration(out))})")
    print("CHAPTERS")
    print("\n".join(chapters))


if __name__ == "__main__":
    main()
