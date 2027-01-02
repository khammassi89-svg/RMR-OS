python3 -c "
from tl import T
L=[e for e in T if e[1]=='pov' and 'sp' not in e[4]]; L.sort(key=lambda e:-e[3])
print('\n'.join(e[0] for e in L))" > jobs.txt
pgrep -f pov_long.py >/dev/null || (cd old; [ -s v2.mp4 ] || python3 pov_long.py 2)
(cat jobs.txt; echo SP3) | xargs -P4 -I{} sh -c 'if [ {} = SP3 ]; then cd old && python3 pov_long.py 3; else python3 pov2.py {}; fi'
sed -i 's/max_workers=4/max_workers=4/' /dev/null
python3 /home/user/RMR-OS/stories/tools/parallax.py ../hamza/img/free_par.json v
echo ALLDONE
