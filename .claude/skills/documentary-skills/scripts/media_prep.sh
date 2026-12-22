#!/usr/bin/env bash
# Media prep helpers for documentary-skills.
#   media_prep.sh grade   in.mp4 out.mp4 [start_s]   # real footage: 10 s, 1080p, warm grade, no audio
#   media_prep.sh still   in.png out.mp4 in|out|left|right   # AI still -> 9 s Ken Burns clip
#   media_prep.sh amb     in.wav out.wav seconds        # natural ambience bed: looped, faded, quiet, stereo 48k
#   media_prep.sh tts     sid "text" out.wav          # Gemini TTS Arlo / Narration (needs GEMINI_API_KEY in env)
set -euo pipefail
mode=$1; shift
GRADE="eq=saturation=0.88:contrast=1.04,colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,vignette=PI/5"
GRADE_STILL="eq=saturation=0.92:contrast=1.03,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03,vignette=PI/5"
case "$mode" in
  grade)
    in=$1 out=$2 ss=${3:-0} sdr=
    # an HDR source (HLG/PQ) left as is makes hyperframes render the whole film in its 16-bit path, ~50x slower
    ffprobe -v error -select_streams v -show_entries stream=color_transfer -of csv=p=0 "$in" | grep -qE 'arib-std-b67|smpte2084' &&
      sdr="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
    # shrink before the tonemap: on a 4K source it is far slower the other way round
    ffmpeg -y -v error -ss "$ss" -i "$in" -t "${4:-10}" -an \
      -vf "fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,${sdr}$GRADE" \
      -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p "$out" ;;
  still)
    in=$1 out=$2 dir=${3:-in}; sec=${4:-9}; N=$((sec*30))   # 9 s at 30 fps by default
    case "$dir" in
      in)    z="1+0.12*on/$N"; x="iw/2-(iw/zoom/2)"; y="ih/2-(ih/zoom/2)" ;;
      out)   z="1.12-0.12*on/$N"; x="iw/2-(iw/zoom/2)"; y="ih/2-(ih/zoom/2)" ;;
      left)  z="1.12"; x="(iw-iw/zoom)*(1-on/$N)"; y="ih/2-(ih/zoom/2)" ;;
      right) z="1.12"; x="(iw-iw/zoom)*on/$N"; y="ih/2-(ih/zoom/2)" ;;
    esac
    ffmpeg -y -v error -loop 1 -i "$in" -t "$sec" \
      -vf "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,zoompan=z='$z':x='$x':y='$y':d=1:s=1920x1080:fps=30,$GRADE_STILL" \
      -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p "$out" ;;
  amb)
    in=$1 out=$2 len=$3
    ffmpeg -y -v error -stream_loop -1 -i "$in" -t "$len" \
      -af "aformat=channel_layouts=stereo,aresample=48000,highpass=f=60,loudnorm=I=-24:TP=-3:LRA=11,afade=t=in:d=1.5,afade=t=out:st=$(echo "$len - 1.5" | bc):d=1.5" \
      -c:a pcm_s16le "$out" ;;
  tts)
    sid=$1 text=$2 out=$3
    cd /home/user/OpenMontage && source .venv/bin/activate
    timeout 150 python - "$text" "$out" <<'EOF'
import sys
from tools.audio.gemini_tts import GeminiTTS
r = GeminiTTS().execute({"text": sys.argv[1], "voice_id": "en-us-arlo", "style": "Narration", "output_path": sys.argv[2]})
print(r)
EOF
    ;;
  *) echo "unknown mode $mode" >&2; exit 1 ;;
esac
