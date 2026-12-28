# q61.sh "<slugs>": standing render queue, one render at a time. Renders a film once it is approved and both checks are clean; ends when all are rendered or q.stop exists
B=/home/user/OpenMontage/projects; cd $B; declare -A tries
while [ ! -f q.stop ]; do left=0
 for s in $1; do for x in "hf-end short_end_subscribe.mp4 r3.log" "hf $s.mp4 r1.log" "hf-v ${s}_tiktok.mp4 r2.log"; do set -- "$1" $x
  grep -q "^$3 exit 0" $s-doc/render.done 2>/dev/null && continue
  left=1; [ -f $s-doc/approved ] || continue
  grep -q " 0 errors" $s-doc/ck_hf.log && grep -q " 0 errors" $s-doc/ck_hf-v.log || { echo "STOP $s checks"; continue; }
  (cd $s-doc; $B/../.venv/bin/python valid.py | grep BAD) && { echo "STOP $s clip"; continue; }
  tries[$3]=$((${tries[$3]:-0}+1)); [ ${tries[$3]} -gt 3 ] && continue
  echo "$(date +%T) $3"; WORKERS=4 bash $s-doc/render.sh $B/$s-doc $2 $3 $4
 done; done; [ $left = 0 ] && break; sleep 20
done; echo QUEUEDONE
