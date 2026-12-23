cd /home/user/fix; source /home/user/OpenMontage/.venv/bin/activate
one(){ s=$1; P=/home/user/OpenMontage/projects/$s-doc; cp -n /home/user/OpenMontage/projects/zallaqa-doc/kenburns.py $P/
 IDS=$(python -c "
import json,re,os
o=json.load(open('$s.old.json'))['shots']; print(' '.join(sorted({re.match(r'p(\d+)',os.path.basename(o[i]['file'])).group(1) for i in json.load(open('$s.nb.json')) if re.match(r'p\d+',os.path.basename(o[i]['file']))})))")
 python getpx.py $P $IDS; python plan.py $s --grade; python match.py $s $s.old.json /home/user/old/$s.mp4 $(python -c "import json;print(*json.load(open('$s.nb.json')))"); echo "S1DONE $s"; }
for s in $@; do one $s > s1_$s.log 2>&1; done
