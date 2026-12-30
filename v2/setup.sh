#!/bin/zsh
# setup.sh: renderer (playwright-core + Chromium) and the Python environment for the score
set -e; cd ${0:a:h}
npm install --no-fund --no-audit
npx playwright-core install --no-shell chromium
[[ -x .venv/bin/python ]] || python3 -m venv .venv
.venv/bin/pip install -q -U pip  # pip 25.2 cannot resolve requirements-voice.txt
.venv/bin/pip install -q -r requirements.txt
