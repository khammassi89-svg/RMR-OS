P=/home/user/OpenMontage/.venv/bin/python; PR=/home/user/OpenMontage/projects
while [ "$(wc -l < /home/user/fix/ck.done)" -lt 4 ]; do sleep 2; done
for j in "baghdad hf " "azhar hf " "baghdad hf-v _v" "azhar hf-v _v"; do set -- $j
 o=$PR/$1-doc/renders/$1$([ $2 = hf-v ] && echo _tiktok).mp4
 $P /home/user/fix/splice.py $PR/$1-doc $2 /home/user/old/$1$3.mp4 $o /home/user/fix/$1$3.segs.json > /home/user/fix/sp_$1_$2.log 2>&1
 echo "$1 $2 exit $?" >> /home/user/fix/sp.done
done
