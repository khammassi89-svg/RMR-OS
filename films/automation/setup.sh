#!/usr/bin/env bash
# Environment setup for the Siyar film agent. Runs from the folder that holds the repository checkouts
# (normally /home/user), so OpenMontage lands beside RMR-OS at ./OpenMontage, where the skill scripts expect it.
set -e
if [ ! -d OpenMontage/.git ]; then git clone --depth 1 https://github.com/OpenMontageInc/OpenMontage.git OpenMontage; fi
cd OpenMontage
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt faster-whisper opencv-python-headless hijridate
mkdir -p projects
