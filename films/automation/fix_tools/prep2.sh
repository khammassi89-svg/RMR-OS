# prep2.sh <slug>: stubs for clips outside the patches, real build (16:9 and 9:16), checks
s=$1; cd /home/user/OpenMontage/projects/$s-doc; source ../../.venv/bin/activate; export CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell HYPERFRAMES_PUPPETEER_CORE=/opt/node22/lib/node_modules/puppeteer-core
python - $s <<'P'
import json,os,sys
for v in json.load(open(f'/home/user/fix/{sys.argv[1]}.fin.json'))['vids']:
    f='hf/'+v['file']
    if not os.path.exists(f): os.makedirs(os.path.dirname(f),exist_ok=True); os.symlink('/home/user/fix/stub.mp4',f)
P
mkdir -p hf/compositions hf-v/compositions renders; python build_vertical.py 2>&1 | tail -1; python /home/user/fix/plan.py $s | tail -1 | cut -c1-900
for h in hf hf-v; do (cd $h; npx --yes hyperframes@0.10.36 check > ../check_$h.log 2>&1); echo "$h: $(grep -o '[0-9]* error(s)' check_$h.log | tr '\n' ' ') $(grep -c 'Check passed' check_$h.log)"; done
T=$(python - $s <<'P'
import json,sys
s=sys.argv[1]; F=json.load(open(f'/home/user/fix/{s}.fin.json')); G=[x for x in json.load(open(f'/home/user/fix/{s}.segs.json')) if x[0]=='new']
t=[round((x['start']+x['end'])/2,1) for x in F['shots'] if any(a+.5<=(x['start']+x['end'])/2<=b for _,a,b in G)]+[round(F['cred']+k,1) for k in(20,30,36)]
print(','.join(map(str,sorted(t))))
P
)
for h in hf hf-v; do rm -rf /tmp/sn_${s}_$h; (cd $h; npx --yes hyperframes@0.10.36 snapshot --at $T -o /tmp/sn_${s}_$h > /tmp/sn_${s}_$h.log 2>&1); done
ffmpeg -v error -y -pattern_type glob -i "/tmp/sn_${s}_hf/frame-*.png" -vf "scale=480:270,tile=4x$(( ($(ls /tmp/sn_${s}_hf/frame-*.png|wc -l)+3)/4 ))" -frames:v 1 /home/user/fix/sn_${s}.jpg
ffmpeg -v error -y -pattern_type glob -i "/tmp/sn_${s}_hf-v/frame-*.png" -vf "scale=216:384,tile=9x$(( ($(ls /tmp/sn_${s}_hf-v/frame-*.png|wc -l)+8)/9 ))" -frames:v 1 /home/user/fix/sn_${s}_v.jpg
echo "P2DONE $s $T"
