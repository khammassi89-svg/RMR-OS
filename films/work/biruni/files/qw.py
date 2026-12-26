import sys
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4);o=float(sys.argv[2])
for s in m.transcribe(sys.argv[1],language='ar',beam_size=1,word_timestamps=False)[0]:print(round(s.start+o,2),round(s.end+o,2),s.text,flush=True)
