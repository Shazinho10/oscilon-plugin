# Scene craft

Contents: helpers, timing, layout, picturing ideas, common mistakes.

## Helpers

`from style_kit import *` gives all of Manim plus the pieces below. The short side of the frame is 8 units on every canvas; `W` and `H` are the full width and height.

| Call | Gives |
| --- | --- |
| `title("...")` | Heading at the top |
| `label("...", size=36, role="text", max_width=None)` | Words. Use this and not `Text`, so fonts and checks work |
| `math(r"E = mc^2")` | Typeset formula, if `latex_for_equations` is true. Otherwise use `label("E = mc²")` |
| `card("...", "primary", width=3, height=1.5)` | Labelled box |
| `node("...", "secondary", radius=0.6)` | Labelled circle |
| `arrow(a, b)` | Arrow between two objects or points |
| `paint(shape, "accent")` | The approved fill and outline on any closed Manim shape |
| `axes([0, 10], [0, 100], "years", "value")` | `(axes, labels)`; move them together as a `VGroup` |
| `curve(ax, fn)` | A real function plotted on the axes |
| `color("accent")` | The hex, for anything else |

Inside a scene:

| Call | Does |
| --- | --- |
| `self.enter(a, b, lag=0.15)` | Brings things in with the approved motion |
| `self.leave(a)` / `self.wipe()` | Removes some / everything but the backdrop |
| `self.morph(old, new)` | Turns one thing into another. Afterwards use `new` |
| `self.stress(a)` | Draws the eye to it |
| `self.play(...)` | Any Manim animation |
| `self.cue("phrase")` | Holds until the narration reaches the phrase |

## Example

```python
from style_kit import *

class SlowLeak(StyledScene):
    def construct(self):
        self.enter(title("Inflation at 10% a year"))
        ax, names = axes([0, 10], [0, 110], "years", "buying power of Rs 100", width=9, height=4)
        VGroup(ax, names).move_to([0, -0.8, 0])
        self.cue("If prices rise")
        self.enter(ax, names)
        f = lambda x: 100 / 1.1 ** x
        self.cue("your money loses")
        self.play(Create(curve(ax, f)), run_time=1.8)
        self.cue("half its")
        dot = node("", "accent", radius=0.14).move_to(ax.c2p(7, f(7)))
        self.enter(dot, label("Rs 51", role="accent").next_to(dot, UR, buff=0.15))
```

## Timing

- Call `cue` just before the change that belongs to those words. Use two to four words copied from the narration; the first match counts.
- The scene pads itself to its full length, so don't add a final `wait`.
- `late` means the animations before that cue are too long. Shorten or merge them. Don't delete the cue.
- `nothing moves for the last ...` means the scene needs another cue, or its idea is too thin.
- Put something on screen in the first half second.
- Aim for a change every one to three seconds, then let an important picture rest for a moment.

## Layout

- One idea at a time, and at most about seven things on screen.
- Keep 0.5 units clear at the edges. Text at 28 or larger, or 36 on vertical video.
- On-screen words are short labels, not the narration written out.
- Use the space: a single small object in the middle of an empty frame looks unfinished.
- On vertical video, stack things top to bottom and keep graphs under 7 wide.
- Build related things as one `VGroup` and arrange them (`arrange`, `arrange_in_grid`, `next_to`) instead of guessing coordinates.

## Picturing ideas

Move the same object through its stages instead of swapping pictures. That is what shows how something works.

| Kind of idea | Picture | Example |
| --- | --- | --- |
| Quantity changing | A real curve drawn over time, one point marked | Compound interest, population |
| Comparison | Same shape, two sizes, side by side | Wages against rent |
| Part of a whole | A grid of units, some dimmed | 4 of 10 patients |
| Cause and effect | Cards joined by arrows, a pulse travelling along | Supply chain, chain reaction |
| Cycle | Nodes on a circle, highlight moving round | Water cycle, business cycle |
| Sequence in time | A line with events landing on it | Causes of a war |
| Hierarchy or structure | A tree growing from its root | Court system, taxonomy |
| Rule or decision | A path that forks, a dot that takes one branch | Contract terms, triage |
| Hidden mechanism | An outline opens to show the parts inside | Cell, engine, neural network |
| Flow or limit | Dots moving through a narrowing channel | Traffic, bandwidth, cash flow |
| Probability | Many dots falling into bins | Risk, diagnostic tests |
| Transformation | A shape or formula morphing step by step | Proofs, encryption |

Domain care:

- **Science:** conserve atoms, charge and energy. Label axes and units. Say when something isn't to scale.
- **Finance and economics:** compute every figure, state the assumed rate, and start bar charts at zero.
- **Medicine and law:** keep to what the script supports. Add no advice.
- **History and politics:** keep dates in true proportion on a timeline, and neutral wording on contested events.
- **Software:** follow the real order of operations, not a simplified one that is wrong.

## Common mistakes

- `Text("...")` directly: wrong font, poor letter spacing, and the overlap check can't see it.
- After `Transform(a, b)`, `a` is on screen and not `b`. `self.morph` avoids the confusion.
- `set_opacity(0)` leaves an object in the scene. Use `self.leave`.
- Animating an object and a group that contains it in the same `play` gives odd results. Animate one.
- An object that follows another needs `always_redraw` or an updater. For a changing number use a `ValueTracker` with `always_redraw(lambda: label(...))`.
- `Indicate` on a very large object shakes the whole frame. Stress a part of it.
