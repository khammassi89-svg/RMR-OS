# autopost.sh "<slugs>": after each finished render run post.sh, then put the three upload copies on Drive (one at a time). Results: <slug>-doc/drive_{film,tiktok,short}.log
B=/home/user/OpenMontage/projects; G="python3 /home/user/RMR-OS/films/automation/gdrive_upload.py upload"; cd $B
while [ ! -f q.stop ]; do left=0
 for s in $1; do D=$s-doc
  [ -f $D/post_wide.done ] || { left=1; grep -q "^$s.mp4 exit 0" $D/render.done 2>/dev/null && { bash post.sh $s wide; $G $B/$D/renders/up_$s.mp4 > $D/drive_film.log 2>&1; echo "$(date +%T) $s wide"; }; }
  [ -f $D/post_tall.done ] || { left=1; grep -q "^${s}_tiktok.mp4 exit 0" $D/render.done 2>/dev/null && { bash post.sh $s tall; $G $B/$D/renders/up_${s}_tiktok.mp4 > $D/drive_tiktok.log 2>&1; $G $B/$D/renders/$s-short.mp4 > $D/drive_short.log 2>&1; echo "$(date +%T) $s tall"; }; }
 done; [ $left = 0 ] && break; sleep 10; done; echo POSTDONE
