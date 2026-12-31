"""Style kit: draws every scene from the approved style.json.

In a scene file:  from style_kit import *
Paths come from environment variables that preview.py and render.py set:
  MCA_STYLE  style.json       MCA_PLAN    plan.json (optional)
  MCA_REPORT report to write  MCA_DRAFT   "1" for a fast, low-resolution render
"""
import json
import os
import re
import shutil

import manimpango
from manim import *

FEELS = ("smooth", "snappy", "bouncy", "drawn")
FILLS = ("solid", "tint", "outline")
BACKDROPS = ("none", "grid", "dots")


def _load(var):
    path = os.environ.get(var)
    if not path:
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


STYLE = _load("MCA_STYLE")
PLAN = _load("MCA_PLAN")
if not STYLE:
    raise SystemExit("MCA_STYLE is not set. Render with scripts/render.py or scripts/preview.py.")

C = STYLE["colors"]
SHAPE = {"stroke": 4, "corner": 0.2, "fill": "tint", "glow": False, **STYLE.get("shape", {})}
MOTION = {"feel": "smooth", "pace": 1.0, **STYLE.get("motion", {})}
CANVAS = {"width": 1920, "height": 1080, "fps": 30, **STYLE.get("canvas", {})}

# The short side is always 8 units, so sizes mean the same on every canvas.
_w, _h = CANVAS["width"], CANVAS["height"]
_scale = 480 / min(_w, _h) if os.environ.get("MCA_DRAFT") == "1" else 1
config.pixel_width = int(round(_w * _scale / 2)) * 2
config.pixel_height = int(round(_h * _scale / 2)) * 2
config.frame_rate = 15 if _scale != 1 else CANVAS["fps"]
config.frame_width = 8 * _w / min(_w, _h)
config.frame_height = 8 * _h / min(_w, _h)
config.background_color = C["background"]
W, H = config.frame_width, config.frame_height
SAFE = 0.5  # keep this much clear at every edge

_installed = set(manimpango.list_fonts())
NOTES = []


def _font(role):
    want = STYLE.get("fonts", {}).get(role, "")
    if want and want not in _installed:
        note = f"font '{want}' is not installed; a default was used"
        if note not in NOTES:
            NOTES.append(note)
        return ""
    return want


def color(name):
    """A role from the style ('primary') or a hex value."""
    return C.get(name, name)


def luminance(hex_color):
    v = hex_color.lstrip("#")
    rgb = [int(v[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def readable_on(fill):
    """Whichever of the style's own text and background colors reads better."""
    return max((C["text"], C["background"]), key=lambda c: contrast(c, color(fill)))


def label(text, size=36, role="text", heading=False, max_width=None):
    """On-screen words. Set large then scaled, because Pango kerns small text badly."""
    kwargs = {"font": _font("heading" if heading else "body")}
    if heading:
        kwargs["weight"] = BOLD
    m = Text(str(text), font_size=144, color=color(role), **kwargs)
    m.scale(size / 144)
    limit = max_width or W - 2 * SAFE
    if m.width > limit:
        m.scale_to_fit_width(limit)
    m.mca_label = str(text)
    return m


def title(text, size=56):
    return label(text, size=size, heading=True).to_edge(UP, buff=SAFE + 0.1)


def math(tex, size=48, role="text"):
    """Typeset maths. Needs latex and dvisvgm; check_env.py says if they are present."""
    if not (shutil.which("latex") and shutil.which("dvisvgm")):
        raise RuntimeError("LaTeX is not available: write this formula with label() instead")
    m = MathTex(tex, font_size=size, color=color(role))
    m.mca_label = tex
    return m


def paint(shape, role="primary"):
    """Give any closed shape the approved fill and outline."""
    c = color(role)
    kind = SHAPE["fill"]
    if kind == "solid":
        shape.set_fill(c, 1).set_stroke(c, 0)
    elif kind == "tint":
        shape.set_fill(interpolate_color(ManimColor(C["background"]), ManimColor(c), 0.22), 1)
        shape.set_stroke(c, SHAPE["stroke"])
    else:
        shape.set_fill(C["background"], 1).set_stroke(c, SHAPE["stroke"])
    return shape


def _text_role(role):
    return readable_on(role) if SHAPE["fill"] == "solid" else C["text"]


def glow(shape, role="primary"):
    """Soft halo, only when the style asks for one. Returns a group: halo, shape."""
    if not SHAPE["glow"]:
        return VGroup(shape)
    halo = VGroup(*[shape.copy().set_fill(opacity=0).set_stroke(color(role), w, 0.10)
                    for w in (12, 22, 34)])
    return VGroup(halo, shape)


def card(text, role="primary", size=34, width=None, height=None):
    """A labelled box."""
    words = label(text, size=size, role=_text_role(role),
                  max_width=(width - 0.5) if width else None)
    w, h = width or words.width + 0.8, height or max(words.height + 0.6, 1.0)
    box = paint(RoundedRectangle(width=w, height=h, corner_radius=min(SHAPE["corner"], h / 2 - 0.01, w / 2 - 0.01)), role)
    return VGroup(glow(box, role), words.move_to(box))


def node(text="", role="primary", radius=0.6, size=32):
    """A circle, with an optional short label inside."""
    dot = paint(Circle(radius=radius), role)
    group = VGroup(glow(dot, role))
    if text:
        group.add(label(text, size=size, role=_text_role(role), max_width=radius * 1.5).move_to(dot))
    return group


def _edge(mob, toward, gap):
    """Where the line from mob's centre to `toward` leaves its bounding box."""
    c, d = mob.get_center(), toward - mob.get_center()
    far = min([half / abs(x) for half, x in ((mob.width / 2 + gap, d[0]), (mob.height / 2 + gap, d[1]))
               if abs(x) > 1e-6] or [0])
    return c + d * min(far, 0.5)


def arrow(start, end, role="muted", gap=0.12, **kw):
    """Straight arrow between two points or two objects, stopping just short of each."""
    a = start.get_center() if isinstance(start, Mobject) else np.array(start, dtype=float)
    b = end.get_center() if isinstance(end, Mobject) else np.array(end, dtype=float)
    p = _edge(start, b, gap) if isinstance(start, Mobject) else a
    q = _edge(end, a, gap) if isinstance(end, Mobject) else b
    return Arrow(p, q, **{"stroke_width": max(SHAPE["stroke"], 3), "tip_length": 0.22, "buff": 0,
                          "color": color(role), **kw})


def axes(x_range, y_range, x_label="", y_label="", width=None, height=None):
    """Styled axes plus labels, as (axes, labels)."""
    ax = Axes(x_range=x_range, y_range=y_range, x_length=width or W * 0.7,
              y_length=height or min(H * 0.55, 5), tips=False,
              axis_config={"color": color("muted"), "stroke_width": 3, "include_ticks": False})
    names = VGroup()
    if x_label:
        names.add(label(x_label, size=28, role="muted").next_to(ax.x_axis, DOWN, buff=0.2))
    if y_label:
        names.add(label(y_label, size=28, role="muted").next_to(ax.y_axis.get_top(), UP, buff=0.2))
    return ax, names


def curve(ax, fn, role="primary", **kw):
    return ax.plot(fn, color=color(role), stroke_width=SHAPE["stroke"] + 2, **kw)


def _words(text):
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)?", text.lower())


class StyledScene(MovingCameraScene):
    """Scene that knows the approved style and its part of the script."""

    def setup(self):
        super().setup()
        name = type(self).__name__
        self.part = next((s for s in PLAN.get("scenes", []) if s["id"] == name), {})
        self.seconds = self.part.get("seconds", 0)
        self.problems, self.cues, self._seen = [], [], set()
        self.backdrop = self._backdrop()
        if len(self.backdrop):
            self.add(self.backdrop)

    def _backdrop(self):
        kind, g = STYLE.get("backdrop", "none"), VGroup()
        xs = np.arange(0, W / 2 + 0.01, 1)
        ys = np.arange(0, H / 2 + 0.01, 1)
        xs, ys = sorted({*xs, *-xs}), sorted({*ys, *-ys})
        if kind == "grid":
            g.add(*[Line([x, -H / 2, 0], [x, H / 2, 0]) for x in xs])
            g.add(*[Line([-W / 2, y, 0], [W / 2, y, 0]) for y in ys])
            g.set_stroke(C["muted"], 1, 0.18)
        elif kind == "dots":
            g.add(*[Dot([x, y, 0], radius=0.03) for x in xs for y in ys])
            g.set_fill(C["muted"], 0.3)
        return g.set_z_index(-100)

    # --- motion in the approved feel -------------------------------------
    def _time(self, base):
        return max(base * MOTION["pace"], 0.1)

    def enter(self, *mobs, lag=0.15, run_time=None):
        feel = MOTION["feel"]
        if feel == "bouncy":
            anims = [GrowFromCenter(m, rate_func=rate_functions.ease_out_back) for m in mobs]
            t = 0.6
        elif feel == "snappy":
            anims = [FadeIn(m, shift=RIGHT * 0.4, rate_func=rate_functions.ease_out_expo) for m in mobs]
            t = 0.4
        elif feel == "drawn":
            anims = [Write(m) if isinstance(m, Text) else Create(m) for m in mobs]
            t = 1.0
        else:
            anims = [FadeIn(m, shift=UP * 0.2) for m in mobs]
            t = 0.7
        self.play(LaggedStart(*anims, lag_ratio=lag), run_time=run_time or self._time(t + 0.12 * (len(mobs) - 1)))

    def leave(self, *mobs, run_time=None):
        self.play(*[FadeOut(m) for m in mobs], run_time=run_time or self._time(0.4))

    def morph(self, old, new, run_time=None):
        """Turn one object into another; `new` is on screen afterwards."""
        self.play(ReplacementTransform(old, new), run_time=run_time or self._time(0.9))

    def stress(self, mob, role="accent", run_time=None):
        self.play(Indicate(mob, color=color(role), scale_factor=1.12), run_time=run_time or self._time(0.7))

    def wipe(self, run_time=None):
        """Clear everything except the backdrop."""
        rest = [m for m in self.mobjects if m is not self.backdrop]
        if rest:
            self.leave(*rest, run_time=run_time)

    # --- timing ----------------------------------------------------------
    def now(self):
        return self.renderer.time

    def cue(self, phrase):
        """Hold until the narration reaches `phrase`, which must be in this scene's narration."""
        times = self.part.get("times", {})
        if phrase in times:
            t = times[phrase]
        else:
            said, want = _words(self.part.get("narration", "")), _words(phrase)
            hits = [i for i in range(len(said) - len(want) + 1) if said[i:i + len(want)] == want]
            if not want or not hits:
                self.problems.append(f"cue not in narration: '{phrase}'")
                return
            t = hits[0] / len(said) * self.seconds
        gap = t - self.now()
        if gap > 1 / config.frame_rate:
            self.wait(gap)
        elif gap < -0.3:
            self.problems.append(f"late by {-gap:.1f}s at '{phrase}': shorten what comes before it")
        self.cues.append(round(self.now(), 2))

    # --- checks ----------------------------------------------------------
    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._audit()

    def _audit(self):
        """Note words that leave the frame or sit on top of each other."""
        found = []
        for m in self.get_mobject_family_members():
            if hasattr(m, "mca_label"):
                if max([p.get_fill_opacity() for p in m.family_members_with_points()] or [0]) > 0.3:
                    found.append(m)
        cx, cy = self.camera.frame.get_center()[:2]
        hw, hh = self.camera.frame.width / 2, self.camera.frame.height / 2
        for i, m in enumerate(found):
            if (m.get_left()[0] < cx - hw + 0.1 or m.get_right()[0] > cx + hw - 0.1
                    or m.get_bottom()[1] < cy - hh + 0.1 or m.get_top()[1] > cy + hh - 0.1):
                self._note(f"'{m.mca_label}' reaches the edge")
            for n in found[i + 1:]:
                dx = min(m.get_right()[0], n.get_right()[0]) - max(m.get_left()[0], n.get_left()[0])
                dy = min(m.get_top()[1], n.get_top()[1]) - max(m.get_bottom()[1], n.get_bottom()[1])
                if dx > 0.03 and dy > 0.03:
                    self._note(f"'{m.mca_label}' overlaps '{n.mca_label}'")

    def _note(self, text):
        if text not in self._seen:
            self._seen.add(text)
            self.problems.append(f"{text} (at {self.now():.1f}s)")

    def tear_down(self):
        left = self.seconds - self.now()
        if self.seconds and left < -0.3:
            self.problems.append(f"runs {-left:.1f}s past its {self.seconds:.1f}s")
        elif left > 1 / config.frame_rate:
            if left > 4:
                self.problems.append(f"nothing moves for the last {left:.1f}s")
            self.wait(left)
        elif not self.seconds:
            self.wait(0.6)
        out = os.environ.get("MCA_REPORT")
        if out:
            with open(out, "w", encoding="utf-8") as f:
                json.dump({"problems": self.problems + NOTES, "cues": self.cues,
                           "seconds": round(self.now(), 2)}, f)
        super().tear_down()
