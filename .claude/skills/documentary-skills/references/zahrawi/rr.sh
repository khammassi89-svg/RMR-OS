P=$1; WORKERS=4 bash $P/render.sh $P hf zahrawi.mp4 r1.log; WORKERS=4 bash $P/render.sh $P hf-v zahrawi_tiktok.mp4 r2.log; echo ALL >> $P/render.done
