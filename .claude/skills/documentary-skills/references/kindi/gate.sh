# gate.sh <slug>: wait for chain.sh, render both cuts only if both checks are clean
P=/home/user/OpenMontage/projects/$1-doc; cd $P
while [ ! -f chain.done ]; do sleep 3; done
for h in hf hf-v; do
  grep -q "exit 0" ck_$h.log || { echo "STOP $h exit"; exit 1; }
  grep "errors" ck_$h.log | grep -v " 0 errors" && { echo "STOP $h errors"; exit 1; }
done
/home/user/OpenMontage/.venv/bin/python valid.py | grep BAD && { echo "STOP short clip"; exit 1; }
while pgrep -f "hyperframes.* render " >/dev/null; do sleep 5; done
echo RENDER; bash rr.sh $P
