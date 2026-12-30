ffmpeg -v error -y -i vis.mp4 -i mix_raw.wav -filter_complex "[0:v]noise=alls=2:allf=t,ass=film.ass:fontsdir=fonts,format=yuv420p,split[a][b];[b]scale=1280:720:flags=bicubic[p];[1:a]volume=2.8dB,alimiter=limit=0.8:level=0,asplit[x][y]" \
 -map "[a]" -map "[x]" -c:v libx264 -preset veryfast -crf 21 -maxrate 6M -bufsize 12M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/hamza_feather_1080p.mp4 \
 -map "[p]" -map "[y]" -c:v libx264 -preset veryfast -crf 25 -maxrate 1200k -bufsize 2400k -c:a aac -b:a 128k -ar 48000 -movflags +faststart out/hamza_feather_phone.mp4
echo done > enc.ok
