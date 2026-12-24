import sys,json
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
s,_=m.transcribe(sys.argv[1],language='ar',beam_size=1)
for x in s: print(round(x.start,1),round(x.end,1),x.text)
