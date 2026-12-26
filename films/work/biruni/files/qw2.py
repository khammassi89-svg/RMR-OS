import sys
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for s in m.transcribe('raw/q2.wav',language='ar',beam_size=5,word_timestamps=True)[0]:print([(w.word,round(w.start+3958,2),round(w.end+3958,2)) for w in s.words])
