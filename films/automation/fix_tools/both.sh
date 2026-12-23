s=$1; q=$2; n=$3; d=/home/user/OpenMontage/projects/$s-doc; cd $d; cp -n build.py build.old.py 2>/dev/null
[ $s = qutayba ] && sed -i 's/@والنبذ/@والوفاء/' build.py; [ $s = zengi ] && sed -i 's/@والأخذ/@ثم/' build.py
cp build.py /tmp/$s.b; cp build.old.py build.py
cp artifacts/quran/$q.old.wav hf/assets/audio/$q.wav; cp artifacts/quran/$q.old.json artifacts/quran/$q.json
[ $n != - ] && { cp artifacts/$n.old.wav hf/assets/audio/$n.wav; cp artifacts/word_times.old.json artifacts/word_times.json; }
python /home/user/fix/tl.py $d $s.old 2>&1 | tail -2
cp /tmp/$s.b build.py; cp /tmp/new_${s}_q.wav hf/assets/audio/$q.wav; cp /tmp/new_${s}_q.json artifacts/quran/$q.json; [ $n != - ] && { cp /tmp/new_${s}_n.wav hf/assets/audio/$n.wav; cp /tmp/new_${s}_w.json artifacts/word_times.json; }
python /home/user/fix/tl.py $d $s.new 2>&1 | tail -4
