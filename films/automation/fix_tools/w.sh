# w.sh slug h|v : wait (up to 9.5 min) until that cut is rendered and checked, then prepare publishing
c=hf; [ $2 = v ] && c=hf-v; L=/home/user/fix/rq_$1.log
for i in $(seq 1 56); do grep -q "^RQ $1 $c " $L 2>/dev/null && break; sleep 10; done
grep -q "^RQ $1 $c 0" $L 2>/dev/null || { tail -1 $L | cut -c1-200; echo "not ready $(date +%T)"; exit 0; }
grep -B5 "^RQ $1 $c 0" $L | grep 'dur\|joints\|stub\|^I ' | cut -c1-420; bash /home/user/fix/pubprep.sh $1 $2 $3
