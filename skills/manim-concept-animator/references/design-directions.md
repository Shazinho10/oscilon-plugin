# Design directions

## The style file

```json
{
  "name": "Broadsheet",
  "idea": "A financial newspaper's chart page, drawn by hand in front of you",
  "colors": {
    "background": "#F6EFE3", "surface": "#FFFFFF", "text": "#1E1B18", "muted": "#83796C",
    "primary": "#1F5C4D", "secondary": "#2F4B8F", "accent": "#B8402A"
  },
  "fonts": {"heading": "Lora", "body": "Source Sans 3"},
  "shape": {"stroke": 3, "corner": 0.02, "fill": "outline", "glow": false},
  "backdrop": "none",
  "motion": {"feel": "drawn", "pace": 1.0},
  "canvas": {"width": 1920, "height": 1080, "fps": 30}
}
```

| Part | Choices | What it does |
| --- | --- | --- |
| `primary` | hex | The main subject |
| `secondary` | hex | What it is compared with or connected to |
| `accent` | hex | The one thing to look at now; use sparingly |
| `muted` | hex | Axes, arrows, minor labels |
| `surface` | hex | Panels behind groups |
| `shape.fill` | `solid`, `tint`, `outline` | Bold, soft or technical |
| `shape.corner` | 0 to 0.6 | Strict to friendly |
| `shape.stroke` | 2 to 7 | Fine to chunky |
| `shape.glow` | true or false | Soft halo; only on dark backgrounds |
| `backdrop` | `none`, `grid`, `dots` | Quiet texture |
| `motion.feel` | `smooth`, `snappy`, `bouncy`, `drawn` | How things arrive |
| `motion.pace` | 0.7 to 1.5 | Above 1 is slower |

Use only fonts that `check_env.py` lists. For a script that isn't Latin, such as Urdu, Hindi or Chinese, pick a font that covers it and check the letters in the preview.

## Making directions that differ

Three recolors of one layout give the user nothing to choose between. Start each direction from a different real thing in or near the domain, and let that decide every setting. For a history channel: a museum label, a wartime map room, a school textbook from the 1960s. For medicine: an anatomical plate, a monitor in a ward, a friendly clinic leaflet.

Then check the set. Any two directions should differ in at least four of: light or dark background, hue family, fill, corner, heading font, backdrop, motion.

- Don't open every project with the same trio. Dark navy with neon, and cream with a serif, are easy defaults; use them only when the subject asks for them.
- Think about who watches and where. Children, executives and exam students need different energy. Phones need thicker strokes and larger type.
- Name each direction with an image someone can picture, not "Modern" or "Clean".
- Respect meaning the domain already gives to color, such as red for loss, or oxygen in chemistry.

## Readability

`preview.py` prints `CHECK` when a color is too close to the background (text needs contrast 7, the others 3) or when two roles look alike. Fix these unless the user insists on the color.

About one man in twelve has trouble telling red from green, so don't let that pair alone carry the meaning. Add a label, a position or a clear difference in brightness.

## From the user's own material

- **Colors only:** give the roles by job. The strongest brand color is usually `primary`; the brightest, used least, is `accent`.
- **Reference image:** look at it and note the background, two or three dominant colors, line weight, corner shape and mood. Take those qualities. Don't copy logos, characters or a specific artwork.
- **"Like [a channel or brand]":** ask or infer which quality they mean (dark background, slow pace, hand-drawn lines) and build an original look with it.
- **Words such as "calm" or "futuristic":** change color, shape *and* motion to match, then show it.
