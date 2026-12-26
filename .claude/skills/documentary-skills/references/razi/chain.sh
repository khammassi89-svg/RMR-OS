PY=/home/user/OpenMontage/.venv/bin/python
while pgrep -f "^[^ ]*python prep.py" >/dev/null; do sleep 2; done
$PY prep.py --skip > prep2.log 2>&1; $PY valid.py > valid.log; $PY prep.py --skip >> prep2.log 2>&1; $PY build.py > build.log 2>&1; echo "exit $?" >> build.log
$PY build_vertical.py > buildv.log 2>&1; echo "exit $?" >> buildv.log
bash ck.sh hf & bash ck.sh hf-v & wait; echo CHAINDONE > chain.done
