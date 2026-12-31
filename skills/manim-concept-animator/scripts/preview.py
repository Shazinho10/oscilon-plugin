#!/usr/bin/env python3
"""Render the same short scene in every candidate look, for the user to compare.

  preview.py PROJECT/round-1

The folder holds preview.py (a StyledScene class called Preview) and one
style file per look: A.json, B.json, C.json. Writes A.mp4 ... and compare.png.
"""
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import ROLES, grab, load_style, render_scene, sheet


def main():
    folder = Path(sys.argv[1])
    source = folder / "preview.py"
    styles = sorted(folder.glob("*.json"))
    if not source.exists() or not styles:
        sys.exit(f"{folder} needs preview.py and at least one style file such as A.json")
    jobs, bad = [], False
    for path in styles:
        style, errors, warnings = load_style(path)
        for w in errors + warnings:
            print(f"{path.stem}: {'ERROR' if w in errors else 'CHECK'} {w}")
        bad = bad or bool(errors)
        jobs.append((path, style))
    if bad:
        sys.exit(1)

    def run(job):
        return render_scene(source, "Preview", job[0], draft=False)

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(run, jobs))
    tiles = []
    for (path, style), (video, report, error) in zip(jobs, results):
        if not video:
            print(f"{path.stem}: FAILED\n{error}")
            bad = True
            continue
        shutil.copy(video, folder / f"{path.stem}.mp4")
        for p in report.get("problems", []):
            print(f"{path.stem}: CHECK {p}")
        end = report.get("seconds", 1)
        tiles.append((grab(video, [max(end - 0.3, 0)])[0], f"{path.stem}  {style.get('name', '')}",
                      [style["colors"][r] for r in ROLES]))
    if tiles:
        sheet(tiles, folder / "compare.png", cols=2 if len(tiles) == 4 else 3)
        print(f"wrote {folder / 'compare.png'} and {len(tiles)} clip(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
