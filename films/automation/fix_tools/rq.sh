# rq.sh slug... : render + splice both cuts of prepared films, one after another
cd /home/user/fix; P=/home/user/OpenMontage/projects; source /home/user/OpenMontage/.venv/bin/activate
for s in $@; do for c in hf hf-v; do x=; y=; [ $c = hf-v ] && { x=_v; y=_tiktok; }
 python splice.py $P/$s-doc $c /home/user/old/$s$x.mp4 $P/$s-doc/renders/$s$y.mp4 $s.segs.json >> rq_$s.log 2>&1 && python seams.py $s $y >> rq_$s.log 2>&1; echo "RQ $s $c $? $(date +%T)" >> rq_$s.log; done; done
