P=$1; WORKERS=4 bash $P/render.sh $P hf battani.mp4 r1.log; WORKERS=4 bash $P/render.sh $P hf-v battani_tiktok.mp4 r2.log; echo ALL >> $P/render.done
