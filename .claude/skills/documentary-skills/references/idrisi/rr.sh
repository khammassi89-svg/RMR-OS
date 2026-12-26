P=$1; WORKERS=4 bash $P/render.sh $P hf idrisi.mp4 r1.log; WORKERS=4 bash $P/render.sh $P hf-v idrisi_tiktok.mp4 r2.log; echo ALL >> $P/render.done
