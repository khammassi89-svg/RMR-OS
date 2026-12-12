# edge-tts يحلّ محل Gemini TTS مجاناً

أفضل بديل مجاني فعلاً لـ Gemini TTS في سرد مقاطع YouTube القصيرة بصوت سعودي، من حاوية Linux بلا GPU وبلغة Python، هو مكتبة **`edge-tts`** مع الصوت **`ar-SA-HamedNeural`** (أو `ar-SA-ZariyahNeural` للصوت النسائي). لا تحتاج مفتاح API ولا حساباً ولا بطاقة، وتعمل على CPU لأن التوليد يجري على خوادم Microsoft، وتعطي توقيتاً لكل كلمة يصلح للترجمة المصاحبة ([edge-tts](https://github.com/rany2/edge-tts)). نقطة ضعفها قانونية لا تقنية: **لا توجد أي وثيقة رسمية من Microsoft تمنح حق الاستخدام التجاري** لهذه الأصوات، ومنتدى Microsoft نفسه أقرّ بذلك ([Microsoft Q&A](https://learn.microsoft.com/en-au/answers/questions/5925556/commercial-use-of-edge-read-aloud-voices-via-edge)). من ناحية اللهجة، أصوات ar-SA هي فصحى بنبرة سعودية وليست نجدية عامية. اللهجة النجدية الحقيقية موجودة في نماذج مفتوحة جديدة، أبرزها **NAMAA-Saudi-TTS** (رخصة MIT) و**Fasee7-Najdi-Small** (رخصة Apache-2.0)، لكنها أبطأ من الزمن الحقيقي بكثير على CPU. وأكثر النماذج النجدية إقناعاً على الورق (Habibi SAU وSaudi-tts-v4 وNAMAA-Saudi-TTS-V2) **غير تجارية** لأنها مدرّبة على بيانات SADA. أما في جانب الأدوات، فلا توجد مهارة Claude Code أو خادم MCP مخصص للعربية. الموجود مهارات وخوادم تغلّف edge-tts وتعمل مع أي صوت `ar-*`، وكل مهارات "الصوت المجاني المدمج" القائمة على Kokoro (مثل stickman وHyperFrames) **لا تدعم العربية**.

> **ملاحظة من هذا المشروع:** في 12 ديسمبر 2026 شُغّل `edge-tts` بالصوت `ar-SA-HamedNeural` بنجاح عبر `remotion-video/scripts/edge_tts_parts.py`، فأنتج الأجزاء التسعة كلها لمقطع Short سعودي، مع حدّ كلمة (WordBoundary) لكل كلمة.

## edge-tts يغطي 16 لهجة عربية دون مفتاح، لكن بلا ضمان تجاري

تعرض المكتبة في إصدارها 7.4.2 **32 صوتاً عربياً عصبياً**، ذكراً وأنثى لكل بلد من 16 بلداً، منها السعودية والإمارات والكويت وقطر والبحرين وعُمان، ومعها تونس (`ar-TN-HediNeural` و`ar-TN-ReemNeural`). جُرّبت المكتبة فعلياً في 11 ديسمبر 2026، فولّدت MP3 وملف SRT بتوقيت لكل كلمة ([edge-tts](https://github.com/rany2/edge-tts)). أهم تفصيل تقني أن الإصدار السابع يرسل افتراضياً حدود الجمل فقط، فيجب تمرير `boundary="WordBoundary"` للحصول على توقيت كل كلمة، والإزاحات تأتي بوحدات 100 نانوثانية. هذا يفسر سبب قول بعض المهارات إن edge-tts يعطي توقيتاً على مستوى المقطع لا الكلمة: المشكلة في الإعداد الافتراضي لا في الخدمة.

```bash
pip install -U edge-tts
edge-tts --voice ar-SA-HamedNeural --rate=+5% -f script.txt --write-media out.mp3 --write-subtitles out.srt
```

```python
import asyncio, edge_tts
async def main(text):
    comm = edge_tts.Communicate(text, "ar-SA-HamedNeural", rate="+5%", boundary="WordBoundary")
    sub = edge_tts.SubMaker()
    with open("out.mp3", "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": sub.feed(ch)
    open("out.srt", "w", encoding="utf-8").write(sub.get_srt())
asyncio.run(main(open("script.txt", encoding="utf-8").read()))
```

المخاطر هنا مخاطر استقرار وترخيص. المكتبة تعتمد على نقطة خدمة غير رسمية تابعة لميزة Read Aloud في Edge، وقد **تعطلت على نطاق واسع بخطأ 403 ابتداءً من 10 أكتوبر 2026** حين غيّرت Microsoft رمز الحماية Sec-MS-GEC، وكان الحل الترقية إلى أحدث إصدار ([edge-tts #490](https://github.com/rany2/edge-tts/issues/490)، [hermes-agent #140990](https://github.com/NousResearch/hermes-agent/issues/140990)). وسبق ذلك انقطاع مشابه في يناير 2026 ([edge-tts #458](https://github.com/rany2/edge-tts/issues/458)). خلف وكيل TLS، كما في حاويات Claude السحابية، يجب حقن شهادة الوكيل في `edge_tts.network.SSL_CTX`، وهذا ما يفعله سكربت المشروع. أما الترخيص، فإن مواقع خارجية تزعم أن المخرجات "مجانية للاستخدام التجاري" ([edge-tts.com](https://edge-tts.com/)) لا تمثل Microsoft، ورد موظف Microsoft في منتدى Q&A نص على عدم وجود توثيق عام لحقوق الاستخدام التجاري وأوصى بمراجعة قسمها القانوني ([Microsoft Q&A](https://learn.microsoft.com/en-au/answers/questions/5925556/commercial-use-of-edge-read-aloud-voices-via-edge)). لم نجد حالة إزالة معروفة لقنوات تستخدمه، لكن ذلك لا يعني وجود إذن.

## الطبقات المجانية السحابية الرسمية تحسم الترخيص وتفقد اللهجة

لمن يريد وضعاً قانونياً أوضح، توفر Azure AI Speech نفس أصوات `ar-SA-HamedNeural` بمفتاح رسمي، وطبقتها المجانية F0 تعطي **0.5 مليون حرف عصبي شهرياً** ([Azure pricing](https://azure.microsoft.com/en-us/pricing/details/speech/))، أي أكثر من 30 ضعف حاجة 10 مقاطع شهرياً بنحو 1,500 حرف لكل مقطع. ولأن أسماء الأصوات واحدة، يصبح Azure بديلاً احتياطياً لا يتطلب تغيير الصوت إذا تعطل edge-tts. المشكلة أن إجابة في منتدى Microsoft (أكتوبر 2026) تقول إن **F0 لا يمنح حقوق استخدام تجاري** وإن المقاطع المربحة تحتاج الطبقة المدفوعة S0 ([Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/6045956/can-i-use-azure-tts-prebuilt-neural-voices-free-f0)). لم نعثر على البند المقابل في شروط المنتج الرسمية، فالمسألة تبقى غير محسومة.

أوضح مسار تجاري بتكلفة صفرية هو Google Cloud TTS، الذي يمنح **مليون حرف شهرياً مجاناً بأصوات Chirp 3 HD** و4 ملايين بأصوات WaveNet/Standard ([Google pricing](https://cloud.google.com/text-to-speech/pricing)). هذه خدمة مدفوعة لا تُحتسب أول ملايين أحرفها، فتنطبق عليها شروط Google Cloud العادية. غير أن العربية فيها **`ar-XA` "عربية عامة" فقط بلا لكنة سعودية** ([Google voices](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types))، ويتطلب التسجيل حساب فوترة. Amazon Polly يقدم صوتين خليجيين عصبيين، Hala وZayd بلكنة `ar-AE` ([AWS neural voices](https://docs.aws.amazon.com/polly/latest/dg/neural-voices.html))، مع توقيتات الكلمات عبر Speech Marks. لكن الحسابات الجديدة منذ 15 يوليو 2025 تحصل على رصيد 100 إلى 200 دولار وخطة مجانية **تنتهي بعد 6 أشهر** ([Amazon Polly pricing](https://aws.amazon.com/polly/pricing/)).

باقي الخدمات المجانية لا تصلح لقناة مربحة. ElevenLabs المجاني يعطي 10 آلاف رصيد شهرياً **بلا حقوق تجارية ومع إلزامية ذكر المصدر** ([CloudZero](https://www.cloudzero.com/blog/elevenlabs-pricing/)). خطة Fish Audio المجانية "للاستخدام الشخصي فقط" ([fish.audio](https://fish.audio/)). والشركات السعودية الناشئة التي تقدم لهجة نجدية حقيقية تعطي رصيداً صغيراً أو لمرة واحدة، مثل Lahajati بعشرة آلاف نقطة شهرياً بلا بطاقة ([lahajati.ai](https://lahajati.ai/en)) وNabrah بسبعة آلاف رصيد للتجربة ([Nabrah](https://www.nabrah.ai/en/text-to-speech))، ولم نجد شروط استخدامها التجاري على الخطط المجانية.

| الخيار | التكلفة والمفتاح | اللهجة | الاستخدام التجاري | توقيت الكلمات |
|---|---|---|---|---|
| edge-tts | مجاني، بلا مفتاح | ar-SA (فصحى بنبرة سعودية) + 15 بلداً | غير موثق (منطقة رمادية) | نعم (WordBoundary) |
| Azure F0 | 0.5M حرف/شهر، مفتاح | نفس أصوات edge | متنازع عليه | نعم |
| Google Cloud | 1M حرف Chirp 3 HD/شهر، فوترة | ar-XA عامة فقط | نعم (شروط الخدمة المدفوعة) | محدود (غير مؤكد) |
| Amazon Polly | رصيد لمدة 6 أشهر | Zayd/Hala خليجي ar-AE | نعم (شروط AWS) | نعم (Speech Marks) |
| ElevenLabs Free | 10k رصيد/شهر | سعودي/إماراتي | لا، ومع ذكر المصدر | نعم (غير مُختبر) |

## اللهجة النجدية الحقيقية موجودة مفتوحة المصدر لكنها بطيئة على CPU

ظهرت في 2026 منظومة نماذج مفتوحة للهجة السعودية. **NAMAA-Saudi-TTS** نموذج بحجم 0.5B مبني على Chatterbox Multilingual ومضبوط على "كلام سعودي طبيعي" لا فصحى. رخصته MIT وتسمح بالاستخدام التجاري مع ذكر المصدر، ويمكن تشغيله على CPU، لكن بطاقته تحذر من أن غياب التشكيل وكتابة الأرقام كأرقام يضران بالنطق ([HF NAMAA-Saudi-TTS](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS)). **Fasee7-Najdi-Small** مُحوّل LoRA للهجة النجدية فوق VoxCPM2 (2B)، ورخصته Apache-2.0. يعاني أحياناً من تكرار الكلمات، وعلاجه رفع `inference_timesteps` إلى 20-30 وضبط `cfg_value=2.0` ([HF Fasee7](https://huggingface.co/Wittify/Fasee7-Najdi-Small)). أدلة الحفاظ على اللهجة تأتي من دراسة على العامية المصرية في ديسمبر 2026، وهي أقرب مؤشر متاح للهجات الخليج. في تلك الدراسة صنّف مصنف لهجات مخرجات VoxCPM2 مصرية بنسبة 82% مقابل 21% لـ Chatterbox V3 الأساسي، ومنحها 18 مستمعاً أصلياً 3.83 مقابل 1.96 من 5. خلاصة الدراسة أن Chatterbox الأساسي ينطق "الكلمات الصحيحة باللهجة الخاطئة" وينزلق نحو الفصحى، بينما احتفظ النموذج المضبوط على اللهجة (NAMAA المصري) باللهجة بنسبة 93% ([arXiv 2612.01343](https://arxiv.org/html/2612.01343)). لا يوجد تقييم مماثل منشور للهجة النجدية.

ثمن ذلك السرعة. على CPU يعمل VoxCPM2 **أبطأ من الزمن الحقيقي بنحو 31 مرة على خيطين** ([arXiv 2612.01343](https://arxiv.org/html/2612.01343))، وهذا ينطبق على Fasee7. واحتاج Chatterbox Turbo (350M) إلى 5.39 ثانية حساب لكل ثانية صوت على معالج حاسوب محمول ([SocialVik](https://www.socialvik.com/blog/chatterbox-tts-cpu-commercial-use))، فالمتوقع لـ NAMAA (500M) ألا يكون أسرع. بالتقدير التقريبي: سرد مدته 60 ثانية يستغرق بين 5 و10 دقائق على NAMAA، ونحو نصف ساعة على Fasee7. هذا مقبول لمعالجة دفعية ليلية وغير عملي للتجريب السريع. وهناك تحذيران عمليان. أولاً، **مشروع Chatterbox متقاعد وغير مُصان منذ أغسطس 2026**، وكل مخرجاته تحمل علامة Perth المائية التي لا يمكن تعطيلها ([GitHub chatterbox](https://github.com/resemble-ai/chatterbox)). ثانياً، يجب التثبيت من GitHub بإصدار مثبّت لا من PyPI، لأن المحمّل القديم في PyPI رفع معدل خطأ الحروف في العربية من 0.035 إلى 0.230 ([arXiv 2612.01343](https://arxiv.org/html/2612.01343)). ونبهت الدراسة كذلك إلى أن تعديلات Chatterbox المرخصة بـ MIT لا توثق بيانات تدريبها، وأن "الرخصة المتساهلة على Hub ليست دليلاً".

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install git+https://github.com/resemble-ai/chatterbox.git@5de7a54
```

```python
import torchaudio as ta
from huggingface_hub import snapshot_download
from safetensors.torch import load_file
from chatterbox import mtl_tts
ckpt = snapshot_download("NAMAA-Space/NAMAA-Saudi-TTS")
model = mtl_tts.ChatterboxMultilingualTTS.from_pretrained(device="cpu")
model.t3.load_state_dict(load_file(f"{ckpt}/t3_mtl23ls_v2.safetensors", device="cpu"))
model.t3.to("cpu").eval()
wav = model.generate("أنا الحين بروح الشغل وإذا رجعت بمرّ البقالة", language_id="ar")
ta.save("out.wav", wav, model.sr)
```

النماذج النجدية الأكثر تخصصاً ممنوعة تجارياً. نماذج Habibi-TTS الموحدة وSAU وUAE مرخصة **CC-BY-NC-SA-4.0 بسبب بيانات SADA وMixat**، بينما نماذج MSA وEGY وغيرها منه Apache-2.0 ([GitHub Habibi-TTS](https://github.com/SWivid/Habibi-TTS)). وSaudi-tts-v4، الذي يدعم النجدية والحجازية والخليجية، رخصته CC BY-NC-SA 4.0 ([HF Saudi-tts-v4](https://huggingface.co/khalidhabbash/Saudi-tts-v4))، وكذلك NAMAA-Saudi-TTS-V2 ([HF NAMAA V2](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS-V2)). يجب التمييز بين V1 (MIT) وV2 (غير تجاري) لأن بعض المقارنات تخلط بينهما. للفصحى الصرفة، **SILMA TTS** (150M، Apache-2.0) يضيف التشكيل تلقائياً ويثبَّت بـ `pip install silma-tts` ([HF silma-tts](https://huggingface.co/silma-ai/silma-tts))، لكن لا توجد له أرقام سرعة منشورة على CPU. النماذج الصغيرة السريعة كلها فيها عائق: MMS-TTS العربي غير تجاري (CC-BY-NC-4.0) ([HF mms-tts-ara](https://huggingface.co/facebook/mms-tts-ara))، وصوت Piper الوحيد `ar_JO-kareem` أردني فصيح ومبني على صوت Lessac غير التجاري ([loudness.ai](https://loudness.ai/research/piper-tts-voices-ranked/)). وCosyVoice 3 وQwen3-TTS لا يدعمان العربية أصلاً ([arXiv 2612.01343](https://arxiv.org/html/2612.01343)).

## مهارات Claude Code الموجودة تغلّف edge-tts، ولا شيء عربي مخصص

البحث في سجل skills.sh عن `arabic-tts` يعيد "No skills found". المهارة المجانية الأكثر تثبيتاً هي **`aahl/skills@edge-tts`** بنحو 9.8 آلاف تثبيت، وتعمل عبر `uvx edge-tts` مع ملفات SRT ([skills.sh](https://skills.sh/aahl/skills/edge-tts)):

```bash
npx skills add https://github.com/aahl/skills --skill edge-tts
```

لمشاريع Remotion تحديداً توجد **`the-qai-lab/qai-video-skills@edge-tts-remotion`**، وهي تضيف سرداً (MP3 مع SRT) إلى مكوّنات Remotion بلا مفتاح، واجتازت فحوص Gen Agent Trust Hub وSocket وSnyk، لكن عدد تثبيتاتها 53 فقط ([skills.sh](https://skills.sh/the-qai-lab/qai-video-skills/edge-tts-remotion)). مهارة Remotion الرسمية تفترض ElevenLabs، لكنها تسمح صراحة باستبدالها بأي خدمة تنتج ملفاً صوتياً. ومن خوادم MCP، **`s-n-n/edge-tts-mcp`** (MIT) يوفر أدوات `speak` و`list_available_voices` ويُثبَّت بـ `pip install mcp-edge-tts` مع إدخال في `.mcp.json` ([GitHub](https://github.com/s-n-n/edge-tts-mcp))، لكن له نجمة واحدة. خادم yuiseki متوقف منذ أبريل 2025 ([mcp.so](https://mcp.so/server/edge_tts_mcp_server/yuiseki))، ومستودع ElevenLabs MCP المحلي مؤرشف لصالح خادمهم المستضاف ([GitHub](https://github.com/elevenlabs/elevenlabs-mcp)). أما خوادم Piper MCP فمصممة لتشغيل الصوت عبر السماعات لا لإنتاج ملفات تعليق صوتي ([glama](https://glama.ai/mcp/servers/OnyxFalcon/piper-tts-mcp)).

المهارات القائمة على Kokoro لا تصلح للعربية. أداة `npx hyperframes tts` في `media-use` تقبل فقط en وes وfr وhi وit وpt-br وja وzh ([skills.sh media-use](https://skills.sh/heygen-com/hyperframes/media-use))، والصوت المجاني في مهارة stickman المثبتة محلياً هو Kokoro-82M بخريطة لغات لا تشمل العربية. ومهارة `openclaw/openclaw@sherpa-onnx-tts` للتشغيل دون إنترنت **فشلت في فحص Snyk** وهي مرتبطة ببيئة OpenClaw ([skills.sh](https://skills.sh/openclaw/openclaw/sherpa-onnx-tts)). في هذا المشروع، تشكل الأداة الموجودة `remotion-video/scripts/edge_tts_parts.py` عملياً "مهارة" أفضل من أي غلاف خارجي: فهي تقسم النص إلى فقرات، وتعيد المحاولة عند انقطاع الاتصال، وتطابق كلمات النص الأصلي مع توقيتات WordBoundary، وتكتب `words.json` بنفس الصيغة التي ينتجها `align_words.py`.

## الخلاصة

القرار العملي يتوزع على ثلاثة مستويات. edge-tts هو المحرك اليومي لأنه الوحيد الذي يجمع بين التكلفة الصفرية الكاملة وصوت سعودي وتوقيت كلمات أصلي، وقد ثبت عمله في هذا المشروع. Google Cloud بمليون حرف مجاني شهرياً هو الملاذ إذا صار وضوح الترخيص شرطاً لتحقيق الدخل، مع التنازل عن النبرة السعودية. وNAMAA-Saudi-TTS على CPU في وضع دفعي هو الطريق الوحيد المفتوح والتجاري نحو عامية نجدية حقيقية، مع قبول مشروع أساسي متقاعد وبيانات تدريب غير موثقة. والأهم من اختيار المحرك هو بنية الاستدعاء. لو كُتب السكربت بطريقة تسمح باستبدال المحرك (edge-tts ثم Azure بنفس اسم الصوت، أو NAMAA عند الحاجة إلى العامية)، لن يوقف تعطل 403 القادم الإنتاج، وسيمكن الترقية عندما تنشر Microsoft شروطاً واضحة أو يظهر تقييم نجدي مستقل.

بقيت فجوات معرفية واضحة. لا يوجد اختبار استماع أعده متحدثون سعوديون يقارن ar-SA-HamedNeural بـ NAMAA وFasee7 وGemini. لا توجد أرقام سرعة منشورة على CPU لنماذج F5 (SILMA وHabibi). وبند شروط Microsoft الذي يحسم الاستخدام التجاري لم يُعثر عليه بعد. الخطوة الأرخص التي تضيف معلومة حقيقية هي توليد فقرة واحدة من سكربت الحلقة القادمة بالمحركين edge-tts وNAMAA وعرضهما على مستمع سعودي قبل أي استثمار في تشغيل دفعي.
