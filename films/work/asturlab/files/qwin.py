"""qwin.py <video id> <start> <length> : whisper words of a window of projects/qsrc/<id>.mp3 with source times, one segment a line"""
import sys,subprocess
from faster_whisper import WhisperModel
i,a,n=sys.argv[1],float(sys.argv[2]),sys.argv[3];w=f'/tmp/w_{i}_{int(a)}.wav'
subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a),'-i',f'/home/user/OpenMontage/projects/qsrc/{i}.mp3','-t',n,'-ac','1','-ar','16000',w],check=True)
for s in WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2).transcribe(w,language='ar',beam_size=1,word_timestamps=True,condition_on_previous_text=False)[0]:print(i,' '.join(f'{x.word.strip()}[{a+x.start:.1f}]' for x in s.words))
