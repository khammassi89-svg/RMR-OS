# ck.sh <hf|hf-v>: hyperframes check
cd "$(dirname "$0")/$1"; export CHROME=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome HYPERFRAMES_PUPPETEER_CORE=$(npm root -g)/puppeteer-core
npx --yes hyperframes@0.10.36 check > ../ck_$1.log 2>&1; echo "exit $?" >> ../ck_$1.log
