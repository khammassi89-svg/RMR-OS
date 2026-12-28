# pq.sh "<slugs>": standing prep/check queue, one film at a time (a project joins with a `ready` file); ends when all have chain.done
B=/home/user/OpenMontage/projects; cd $B
while [ ! -f q.stop ]; do left=0
 for s in $1; do [ -f $s-doc/chain.done ] && continue; left=1; [ -f $s-doc/ready ] || continue
  while pgrep -f "python prep.py|/chain.sh|chain.sh" >/dev/null; do sleep 4; done
  echo "$(date +%T) $s"; (cd $s-doc; nice -n 12 bash chain.sh > chain.log 2>&1); done
 [ $left = 0 ] && break; sleep 8; done; echo PQDONE
