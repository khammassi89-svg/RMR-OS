PY=/home/user/OpenMontage/.venv/bin/python
ls assets/stills/ai_* > /dev/null 2>&1 || $PY -c "import prep;prep.stills()"   # prep.py --skip does not cut the stills
$PY prep.py --skip > prep2.log 2>&1; $PY valid.py > valid.log; $PY build.py > build.log 2>&1; echo "exit $?" >> build.log
$PY build_vertical.py > buildv.log 2>&1; echo "exit $?" >> buildv.log
bash ck.sh hf & bash ck.sh hf-v & wait; echo CHAINDONE > chain.done
