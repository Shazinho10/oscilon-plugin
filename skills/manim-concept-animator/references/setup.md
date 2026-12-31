# Setup

On the user's own computer, show them the lines for their system and wait for a yes before installing. In a disposable cloud workspace, install directly. If a step fails, check https://docs.manim.community/en/stable/installation.html.

**Mac, with Homebrew**

```bash
brew install cairo pango pkg-config ffmpeg
python3 -m venv ~/.manim-env && ~/.manim-env/bin/pip install manim==0.22.1
```

**Windows (PowerShell)**

```powershell
winget install Gyan.FFmpeg
py -m venv $HOME\.manim-env; & $HOME\.manim-env\Scripts\pip install manim==0.22.1
```

**Ubuntu, Debian or a cloud workspace** (without `sudo` when already root)

```bash
sudo apt-get update && sudo apt-get install -y build-essential python3-dev python3-venv libcairo2-dev libpango1.0-dev pkg-config ffmpeg
python3 -m venv ~/.manim-env && ~/.manim-env/bin/pip install manim==0.22.1
```

Then run this skill's scripts with that environment's Python, such as `~/.manim-env/bin/python`, in place of `python3`. If `check_env.py` says Manim is missing, try that Python before installing: it may be there from last time.

**Formulas** need LaTeX and `dvisvgm`. On Ubuntu: `sudo apt-get install -y texlive-latex-extra dvisvgm`. On a Mac, `brew install --cask mactex-no-gui` is several GB, so suggest it only when the script truly needs typeset maths; `label()` handles simple formulas such as `E = mc²`.
