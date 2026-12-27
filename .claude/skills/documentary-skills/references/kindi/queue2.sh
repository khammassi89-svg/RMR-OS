# queue2.sh: resumable queue. Skips every file already rendered; checks and "approved" are required as in gate.sh
cd /home/user/OpenMontage/projects; B=/home/user/OpenMontage/projects
for s in battuta khaldun jazari firnas; do grep -q "short_end_subscribe.mp4 exit 0" $s-doc/render.done 2>/dev/null || WORKERS=4 bash $s-doc/render.sh $B/$s-doc hf-end short_end_subscribe.mp4 r3.log; done
for s in khaldun jazari firnas kindi; do
 [ -f $s-doc/approved ] && [ -f $s-doc/chain.done ] || { echo "STOP $s"; continue; }
 grep -q " 0 errors" $s-doc/ck_hf.log && grep -q " 0 errors" $s-doc/ck_hf-v.log || { echo "STOP $s checks"; continue; }
 (cd $s-doc; /home/user/OpenMontage/.venv/bin/python valid.py | grep BAD) && { echo "STOP $s clip"; continue; }
 for x in "hf $s.mp4 r1.log" "hf-v ${s}_tiktok.mp4 r2.log"; do set -- $x
  grep -q "^$2 exit 0" $s-doc/render.done 2>/dev/null || WORKERS=4 bash $s-doc/render.sh $B/$s-doc $1 $2 $3; done
done; echo QUEUEDONE
