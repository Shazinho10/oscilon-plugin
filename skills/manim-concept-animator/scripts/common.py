"""Shared by preview.py and render.py: style checks, one-scene renders, contact sheets."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import av
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROLES = ("background", "surface", "text", "muted", "primary", "secondary", "accent")
ALLOWED = {("motion", "feel"): ("smooth", "snappy", "bouncy", "drawn"),
           ("shape", "fill"): ("solid", "tint", "outline")}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(h):
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb(h))]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def load_style(path):
    """Returns (style, errors, warnings)."""
    style = json.loads(Path(path).read_text(encoding="utf-8"))
    c, errors, warnings = style.get("colors", {}), [], []
    for role in ROLES:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c.get(role, ""))):
            errors.append(f"colors.{role} must be a hex value like #1A2B3C")
    for (group, key), ok in ALLOWED.items():
        v = style.get(group, {}).get(key, ok[0])
        if v not in ok:
            errors.append(f"{group}.{key} is '{v}', use one of {', '.join(ok)}")
    if style.get("backdrop", "none") not in ("none", "grid", "dots"):
        errors.append("backdrop must be none, grid or dots")
    if not errors:
        for role, need in (("text", 7), ("muted", 3), ("primary", 3), ("secondary", 3), ("accent", 3)):
            got = contrast(c[role], c["background"])
            if got < need:
                warnings.append(f"{role} on background has contrast {got:.1f}, aim for {need} or more")
        trio = ("primary", "secondary", "accent")
        for i, a in enumerate(trio):
            for b in trio[i + 1:]:
                if sum((x - y) ** 2 for x, y in zip(rgb(c[a]), rgb(c[b]))) ** 0.5 < 70:
                    warnings.append(f"{a} and {b} look too alike to mean different things")
    return style, errors, warnings


def render_scene(source, scene, style, plan=None, draft=True):
    """Render one scene. Returns (path or None, report dict, error text)."""
    tmp = Path(tempfile.mkdtemp(prefix="mca_"))
    report = tmp / "report.json"
    env = {**os.environ, "MCA_STYLE": str(Path(style).resolve()), "MCA_REPORT": str(report),
           "MCA_DRAFT": "1" if draft else "0", "PYTHONWARNINGS": "ignore",
           "PYTHONPATH": os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])}
    env.pop("MCA_PLAN", None)
    if plan:
        env["MCA_PLAN"] = str(Path(plan).resolve())
    run = subprocess.run([sys.executable, "-m", "manim", "render", str(Path(source).resolve()), scene,
                          "--media_dir", str(tmp), "--progress_bar", "none", "-v", "ERROR"],
                         env=env, capture_output=True, text=True)
    made = [p for p in tmp.rglob("*.mp4") if "partial_movie_files" not in p.parts]
    if run.returncode or not made:
        return None, {}, "\n".join((run.stderr + run.stdout).strip().splitlines()[-25:])
    data = json.loads(report.read_text()) if report.exists() else {}
    return made[0], data, ""


def grab(video, times):
    """Frames nearest to the given times, as PIL images."""
    out, times = [], sorted(times)
    with av.open(str(video)) as box:
        last = None
        for frame in box.decode(video=0):
            last = frame
            while len(out) < len(times) and frame.time >= times[len(out)]:
                out.append(frame.to_image())
            if len(out) == len(times):
                break
        while last is not None and len(out) < len(times):
            out.append(last.to_image())
    return out


def sheet(tiles, path, cols, cell_w=640):
    """tiles: list of (image, caption, swatches). Saves one labelled picture."""
    font = ImageFont.load_default(size=22)
    pad, foot = 16, 44 if not any(t[2] for t in tiles) else 84
    cells = [(im.resize((cell_w, round(im.height * cell_w / im.width))), cap, sw) for im, cap, sw in tiles]
    ch = max(im.height for im, _, _ in cells) + foot
    cols = min(cols, len(cells))
    rows = -(-len(cells) // cols)
    out = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (ch + pad) + pad), "#F2F2F2")
    d = ImageDraw.Draw(out)
    for i, (im, cap, sw) in enumerate(cells):
        x, y = pad + (i % cols) * (cell_w + pad), pad + (i // cols) * (ch + pad)
        out.paste(im, (x, y))
        while cap and d.textlength(cap, font=font) > cell_w:
            cap = cap[:-2].rstrip("…") + "…"
        d.text((x + 2, y + im.height + 8), cap, fill="#111111", font=font)
        for j, col in enumerate(sw or []):
            d.rectangle([x + 2 + j * 44, y + im.height + 42, x + 40 + j * 44, y + im.height + 74], fill=col, outline="#999999")
    out.save(path)
