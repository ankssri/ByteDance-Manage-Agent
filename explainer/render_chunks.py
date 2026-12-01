"""
Render the composition in short chunks and join them.

Why: on this machine, HyperFrames renders of the full 76 s composition come out vertically squashed
(the capture is ~943 px tall and stretched to 1080), while short renders (≤ ~16 s) are pixel-exact.
Each chunk is the same index.html with every clip's data-start shifted so the chunk starts at 0, and
the GSAP master timeline wrapped so chunk time 0 maps to composition time `a`.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--src", default="index.html")
ap.add_argument("--chunks", default="0-5,5-12,12-20,20-28,28-36,36-44,44-51,51-59,59-68,68-76",
                help="comma-separated a-b ranges, each ≤ 9 s (longer renders get squashed on this machine)")
ap.add_argument("--out", default="dist/main.mp4")
ap.add_argument("--only", default="", help="re-render only these chunk indices (e.g. 0,3); reuse the others")
ap.add_argument("--fps", default="60")
ap.add_argument("--quality", default="high")
args = ap.parse_args()
CHUNKS = [tuple(float(x) if "." in x else int(x) for x in c.split("-")) for c in args.chunks.split(",")]
FPS, QUALITY = args.fps, args.quality
ONLY = {int(i) for i in args.only.split(",") if i}
TOTAL = CHUNKS[-1][1]

src = (ROOT / args.src).read_text()
work = ROOT / ("chunks" if args.src == "index.html" else "chunks_" + Path(args.src).stem)
if not ONLY:
    shutil.rmtree(work, ignore_errors=True)
work.mkdir(exist_ok=True)


def shift_clips(html: str, a: float, b: float) -> str:
    def repl(m):
        start, dur = float(m.group(2)), float(m.group(3))
        s2, e2 = max(start, a), min(start + dur, b)
        if e2 <= s2:  # clip not in this chunk: park it outside the window
            return f'{m.group(1)}data-start="{b - a + 1}" data-duration="0.01"'
        return f'{m.group(1)}data-start="{round(s2 - a, 3)}" data-duration="{round(e2 - s2, 3)}"'
    # every timed element except the root composition
    return re.sub(r'(<(?:div|video)\b(?![^>]*data-composition-id)[^>]*?)data-start="([\d.]+)" data-duration="([\d.]+)"',
                  repl, html)



def squashed_samples(mp4: Path) -> list:
    """A correct frame has nothing bright in the y=1030–1070 band (scene lines end above ~1000 px).
    In squashed captures the content is stretched ×1.145 and the scene line lands there."""
    from PIL import Image
    tmp = mp4.parent / "scan"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                    "fps=4,crop=1920:40:0:1030,scale=192:4", str(tmp / "f_%04d.png")], check=True)
    bad = []
    for k, f in enumerate(sorted(tmp.glob("f_*.png"))):
        im = Image.open(f).convert("L")
        if sum(1 for y in range(im.size[1]) for x in range(im.size[0]) if im.getpixel((x, y)) > 170) > 8:
            bad.append(k / 4)
    return bad


parts = []
for i, (a, b) in enumerate(CHUNKS):
    d = work / f"c{i}"
    out = d / "out.mp4"
    if ONLY and i not in ONLY:
        assert out.exists(), f"chunk {i} has no earlier render to reuse"
        parts.append(out)
        continue
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
    for f in ("package.json", "hyperframes.json", "meta.json"):
        shutil.copy(ROOT / f, d / f)
    shutil.copytree(ROOT / "assets", d / "assets")
    html = src.replace(f'data-composition-id="main" data-start="0" data-duration="{TOTAL}"',
                       f'data-composition-id="main" data-start="0" data-duration="{b - a}"')
    html = shift_clips(html, a, b)
    # wrap the master timeline: chunk time t -> composition time a + t
    html = html.replace('window.__timelines["main"] = tl;',
                        f'const outer = gsap.timeline({{ paused: true }});\n'
                        f'      tl.seek({a}, false);\n'
                        f'      outer.add(tl.tweenFromTo({a}, {b}, {{ duration: {b - a}, ease: "none", immediateRender: true }}), 0);\n'
                        f'      outer.seek(0, false);\n'
                        f'      window.__timelines["main"] = outer;')
    (d / "index.html").write_text(html)
    for attempt in range(1, 5):
        print(f"chunk {i}: {a}-{b}s (attempt {attempt}) …", flush=True)
        r = subprocess.run(["npx", "--yes", "hyperframes@0.4.43", "render", ".", "--fps", FPS, "--quality", QUALITY,
                            "--workers", "4", "--quiet", "-o", str(out)], cwd=d, capture_output=True, text=True)
        if r.returncode != 0 or not out.exists():
            print(r.stdout[-2000:], r.stderr[-2000:])
            sys.exit(f"chunk {i} failed")
        bad = squashed_samples(out)
        if not bad:
            break
        print(f"  squashed frames at {bad} – re-rendering", flush=True)
    else:
        sys.exit(f"chunk {i} still squashed after 4 attempts")
    parts.append(out)

lst = work / "list.txt"
lst.write_text("".join(f"file '{p}'\n" for p in parts))
(ROOT / "dist").mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(ROOT / args.out)], check=True)
print(f"joined → {args.out}")
