#!/bin/bash
# Run once per fresh session, from studio/assets: installs fonts and Python Playwright.
# Uses the Chromium already on the machine (render.py points at /opt/pw-browsers/chromium); do not run "playwright install".
set -e
mkdir -p ~/.fonts && cp fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null
python3 -c "import playwright" 2>/dev/null || pip install -q playwright
python3 -c "import numpy" 2>/dev/null || pip install -q numpy
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
echo "studio ready"
