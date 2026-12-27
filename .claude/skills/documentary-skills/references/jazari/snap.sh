# snap.sh <hf|hf-v> <times> <outdir>
cd "$(dirname "$0")/$1"; export CHROME=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome HYPERFRAMES_PUPPETEER_CORE=$(npm root -g)/puppeteer-core
npx --yes hyperframes@0.10.36 snapshot --at $2 -o $3 > /dev/null 2>&1
