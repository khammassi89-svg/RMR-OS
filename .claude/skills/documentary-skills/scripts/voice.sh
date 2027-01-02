# voice.sh <slug>...: TTS (whole film, TTS_MODEL), trim, align, voice check for each film; log in <slug>-doc/voice.log, ends with voice.done
export GEMINI_API_KEY=proxy-injected TTS_MODEL=${TTS_MODEL:-gemini-3.8-flash-lite-tts}; P=/home/user/OpenMontage/.venv/bin/python
for s in "$@"; do cd /home/user/OpenMontage/projects/$s-doc; rm -f voice.done
 { $P tts_batch.py; $P trim.py; $P align.py; $P voice_check.py; } > voice.log 2>&1; echo "exit $?" > voice.done; done
