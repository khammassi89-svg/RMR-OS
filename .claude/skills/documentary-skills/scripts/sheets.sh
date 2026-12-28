# sheets.sh <slug>: contact sheets of every shot in both cuts (hz0,hz1.jpg wide; vz0,vz1.jpg tall)
cd /home/user/OpenMontage/projects/$1-doc; P=/home/user/OpenMontage/.venv/bin/python; $P ../times.py; rm -rf z1 z2 z3 z4
t(){ python3 -c "import json;t=json.load(open('times.json'))+[26.5];n=len(t);print(','.join(map(str,t[$1])))"; }
bash snap.sh hf "$(t ':n//2')" $PWD/z1 & bash snap.sh hf "$(t 'n//2:')" $PWD/z2 & wait
bash snap.sh hf-v "$(t ':n:4')" $PWD/z3 & bash snap.sh hf-v "$(t '2:n:4')" $PWD/z4 & wait
rm -f z?/contact*; mv z2/*.png z1/; mv z4/*.png z3/; $P snap_sheet.py z1 hz 360 203 5 40; $P snap_sheet.py z3 vz 180 320 10 40; echo SHEETS > sheets.done
