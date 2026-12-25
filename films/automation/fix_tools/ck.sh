export CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell HYPERFRAMES_PUPPETEER_CORE=/opt/node22/lib/node_modules/puppeteer-core
s=$1; h=$2; T=$3; cd /home/user/OpenMontage/projects/$s-doc/$h
npx --yes hyperframes@0.10.36 check > ../check_$h.log 2>&1
rm -rf /tmp/sn_${s}_$h; npx --yes hyperframes@0.10.36 snapshot --at $T -o /tmp/sn_${s}_$h > /tmp/sn_${s}_$h.log 2>&1
echo "$s $h passed=$(grep -c 'Check passed' ../check_$h.log) $(grep -o '[0-9]* error(s)' ../check_$h.log | tr '\n' ' ') snaps=$(ls /tmp/sn_${s}_$h/*.png | wc -l)" >> /home/user/fix/ck.done
