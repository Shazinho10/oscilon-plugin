#!/usr/bin/env python3
"""Say what is installed. Installs nothing."""
import importlib.util
import json
import shutil

manim = importlib.util.find_spec("manim") is not None
fonts = []
if manim:
    import manimpango
    fonts = sorted(f for f in set(manimpango.list_fonts()) if f and not f.startswith("."))
print(json.dumps({
    "ready": manim,
    "ffmpeg_for_joining_clips": bool(shutil.which("ffmpeg")),
    "latex_for_equations": bool(shutil.which("latex") and shutil.which("dvisvgm")),
    "fonts": fonts,
}, indent=1, ensure_ascii=False))
