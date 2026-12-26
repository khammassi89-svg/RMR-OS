P=$1; WORKERS=4 bash $P/render.sh $P hf biruni.mp4 r1.log; WORKERS=4 bash $P/render.sh $P hf-v biruni_tiktok.mp4 r2.log; echo ALL >> $P/render.done
