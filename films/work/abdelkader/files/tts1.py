import sys;sys.path.insert(0,'/home/user/OpenMontage')
import tools.google_credentials as gc;_g=gc.get_genai_client
gc.get_genai_client=lambda http_options=None,**k:_g(http_options=http_options or {'api_version':'v1beta'},**k)
from tools.audio.gemini_tts import GeminiTTS
r=GeminiTTS().execute({'text':'وفي سنة سبعٍ وخمسين، لم يجد طعامًا يكفيهم، فأطلقهم بلا مقابل. قال الله تعالى في سورة آل عمران:','voice_id':'en-us-arlo','style':'Narration','output_path':sys.argv[1]});print(getattr(r,'success',r),getattr(r,'error',''))
