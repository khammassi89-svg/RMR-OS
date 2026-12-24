cd /home/user/fix; P=/home/user/OpenMontage/projects; source /home/user/OpenMontage/.venv/bin/activate
until grep -q "RQ nuraldin hf-v" rq_nuraldin.log; do sleep 5; done
for s in habasha tariq dakhil qutayba zengi nuraldin; do sed -i "s/^RQ $s/OLDRQ $s/" rq_$s.log; done
for s in habasha tariq dakhil qutayba zengi nuraldin; do python r2.py $s; for c in hf hf-v; do y=; [ $c = hf-v ] && y=_tiktok
 echo "--- r2" >> rq_$s.log; python splice.py $P/$s-doc $c /home/user/fix/base/$s$y.mp4 $P/$s-doc/renders/$s$y.mp4 $s.segs.json >> rq_$s.log 2>&1 && python seams.py $s $y >> rq_$s.log 2>&1; echo "RQ $s $c $? $(date +%T)" >> rq_$s.log; done; done
