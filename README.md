# Oscilon

Oscilon turns a script on any subject into clean, diagram-style explainer animations made with [Manim](https://www.manim.community/). You approve the look before anything is animated.

## How it works

1. **Domain.** Say what field the video is about, such as finance, biology, history or software.
2. **Design.** Give your own colors and style, or choose from design directions rendered as short clips. Mix them, change them or ask for new ones until you are happy.
3. **Script.** Paste your script. Oscilon plans the scenes, animates them in the approved look, checks them for overlapping or cut-off text, and delivers separate clips, one joined video and the source code.

The approved look is saved in a small file that you can reuse, so later videos match.

## Try it

- "Make animations for my personal finance video. I don't have a color scheme yet."
- "Animate this biology script. Our brand colors are #1F5C4D and #F6EFE3."
- "Use the style from last time for this new script."

## Good to know

- It suits diagrams, graphs, processes, timelines and formulas. It doesn't make characters, realistic scenes or edited footage.
- Clips are silent. Timing is estimated from the script unless you supply times from a recording.

## What it runs and your data

- It runs the Python scripts in `skills/manim-concept-animator/scripts` and the Manim scene code Claude writes for your project, on the machine where Claude is working. They read and write files in your project folder and the system's temporary folder.
- It needs Python and Manim, and uses ffmpeg to join clips and LaTeX for typeset formulas if they are present. If something is missing, Claude can install it from the standard package sources listed in `references/setup.md`, and asks first on your own computer.
- The scripts make no network requests, collect no data and need no account or key.

## License

MIT
