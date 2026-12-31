#!/usr/bin/env python3
"""Render the scenes in PROJECT/plan.json with the approved PROJECT/style.json.

  render.py PROJECT --draft            fast, small; writes drafts/ and check sheets
  render.py PROJECT                    full quality; writes clips/ and full.mp4
  render.py PROJECT --draft --only A B just these scenes
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import grab, load_style, render_scene, sheet


def fill_seconds(plan_path):
    """Give scenes without a length an estimate from their word count."""
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    wpm, changed = plan.get("wpm", 150), False
    for s in plan["scenes"]:
        if not s.get("seconds"):
            words = len(re.findall(r"[^\W_]+(?:['’][^\W_]+)?", s.get("narration", "")))
            s["seconds"], changed = round(max(words / wpm * 60 + 0.6, 3), 1), True
    if changed:
        plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    return plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--only", nargs="+", default=[])
    a = ap.parse_args()
    style = a.project / "style.json"
    _, errors, _ = load_style(style)
    if errors:
        sys.exit("\n".join(errors))
    plan = fill_seconds(a.project / "plan.json")
    ids = [s["id"] for s in plan["scenes"]]
    unknown = set(a.only) - set(ids)
    if unknown:
        sys.exit(f"not in plan.json: {', '.join(sorted(unknown))}")
    out = a.project / ("drafts" if a.draft else "clips")
    out.mkdir(exist_ok=True)
    todo = [(i, n) for i, n in enumerate(ids, 1) if not a.only or n in a.only]

    def run(job):
        return render_scene(a.project / "scenes.py", job[1], style, a.project / "plan.json", a.draft)

    bad = False
    with ThreadPoolExecutor(max_workers=3) as pool:
        for (i, name), (video, report, error) in zip(todo, pool.map(run, todo)):
            if not video:
                print(f"{name}: FAILED\n{error}")
                bad = True
                continue
            clip = out / f"{i:02d}_{name}.mp4"
            shutil.copy(video, clip)
            end = report["seconds"]
            # Just after each cue has settled, plus the last frame.
            times = sorted({min(t + 0.9, end - 0.1) for t in report["cues"]} | {end - 0.1})
            sheet([(im, f"{t:.1f}s", None) for im, t in zip(grab(clip, times), times)],
                  out / f"{i:02d}_{name}_check.png", cols=3, cell_w=480)
            problems = report["problems"]
            bad = bad or bool(problems)
            print(f"{name}: {'CHECK' if problems else 'OK'} {end:.1f}s")
            for p in problems:
                print(f"  - {p}")

    if not a.draft:
        clips = [out / f"{i:02d}_{n}.mp4" for i, n in enumerate(ids, 1)]
        if not all(c.exists() for c in clips):
            print("full.mp4 not made: some clips are missing")
        elif not shutil.which("ffmpeg"):
            print("full.mp4 not made: ffmpeg is not installed")
        else:
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
                for c in clips:
                    f.write("file '" + c.resolve().as_posix().replace("'", "'\\''") + "'\n")
            done = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f.name,
                                   "-c", "copy", str(a.project / "full.mp4")], capture_output=True, text=True)
            print("wrote full.mp4" if done.returncode == 0 else f"full.mp4 FAILED {done.stderr}")
            bad = bad or done.returncode != 0
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
