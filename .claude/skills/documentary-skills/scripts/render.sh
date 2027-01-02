#!/usr/bin/env bash
# render.sh <project dir> <hf|hf-v> <out name.mp4> <log>. Start detached: setsid -f bash render.sh ... (a render dies with its parent)
cd "$1/$2"; export PRODUCER_PAGE_UNRESPONSIVE_TIMEOUT_MS=300000 CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell HYPERFRAMES_PUPPETEER_CORE=$(npm root -g)/puppeteer-core
export PRODUCER_HEADLESS_SHELL_PATH=$CHROME   # without it a PUPPETEER_EXECUTABLE_PATH in the environment picks full Chrome and the slow screenshot capture
npx --yes hyperframes@0.10.36 render -q delivery -w ${WORKERS:-3} -o "../renders/$3" > "../$4" 2>&1; echo "$3 exit $? $(date +%T)" >> ../render.done
