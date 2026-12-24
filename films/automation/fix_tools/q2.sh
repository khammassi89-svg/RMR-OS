# q2.sh: processes slugs listed in /home/user/fix/queue.txt one by one (append to extend); stops when it reads END
cd /home/user/fix; i=1
while :; do s=$(sed -n ${i}p queue.txt); [ -z "$s" ] && { sleep 15; continue; }; [ "$s" = END ] && break; bash rq.sh $s; i=$((i+1)); done
