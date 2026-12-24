# after r2.sh: redo any cut that failed (patches already rendered are reused)
cd /home/user/fix; P=/home/user/OpenMontage/projects; source /home/user/OpenMontage/.venv/bin/activate
while pgrep -f "bash /home/user/fix/r2.sh" >/dev/null; do sleep 5; done
for s in qutayba zengi nuraldin; do for c in hf hf-v; do y=; [ $c = hf-v ] && y=_tiktok; grep -q "^RQ $s $c 0" rq_$s.log && continue; sed -i "/^RQ $s $c /d" rq_$s.log
 python splice.py $P/$s-doc $c /home/user/fix/base/$s$y.mp4 $P/$s-doc/renders/$s$y.mp4 $s.segs.json >> rq_$s.log 2>&1 && python seams.py $s $y >> rq_$s.log 2>&1; echo "RQ $s $c $? $(date +%T)" >> rq_$s.log; done; done
