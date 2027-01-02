ffmpeg -v error -y -i vis.mp4 -i mix.wav -filter_complex "[0:v]noise=alls=2:allf=t,ass=free.ass:fontsdir=../hamza/fonts,format=yuv420p,split[a][b];[b]scale=1280:720:flags=bicubic[p];[1:a]volume=4.2dB,aresample=192000,alimiter=limit=0.7:level=0:attack=2:release=60,aresample=48000,asplit[x][y]" \
 -map "[a]" -map "[x]" -c:v libx264 -preset veryfast -crf 21 -maxrate 6M -bufsize 12M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -aac_coder fast -b:a 192k -ar 48000 -movflags +faststart out/free_1080p.mp4 \
 -map "[p]" -map "[y]" -c:v libx264 -preset veryfast -crf 26 -maxrate 1000k -bufsize 2000k -c:a aac -aac_coder fast -b:a 128k -ar 48000 -movflags +faststart out/free_phone.mp4
echo ENCDONE
