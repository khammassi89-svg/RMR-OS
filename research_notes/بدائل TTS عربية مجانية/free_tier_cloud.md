# Free / free-tier cloud TTS for Arabic (Saudi/Gulf) narration, callable from Python — as of 11 Dec 2026

Workload assumed: ~10 videos/month x ~1,500 Arabic chars = ~15,000 chars/month (~1-2 min audio per video).

Quick verdict table (details and sources in the sections below):

| Service | Free quota | Card needed | Commercial/monetized YouTube on free tier | Saudi/Gulf voices | Word timestamps | API key |
|---|---|---|---|---|---|---|
| edge-tts (Edge Read Aloud) | No stated quota (unofficial) | No | Undocumented / grey area | ar-SA-HamedNeural, ar-SA-ZariyahNeural + ar-AE/KW/QA/BH/OM | Yes (WordBoundary -> SRT) | No |
| Azure AI Speech F0 | 0.5M neural chars/month | Azure account (usually card for signup) | Disputed: one MS Q&A answer says F0 has no commercial rights | Same ar-SA/ar-AE/... voices as edge-tts | Yes (SDK WordBoundary) | Yes |
| Google Cloud TTS | 1M Chirp 3 HD / 4M Standard+WaveNet chars/month | Yes (billing account) | Paid-service terms (free tier is just a pricing tier) | ar-XA only ("Arabic Generic"); no Saudi locale | Limited (see gaps) | Yes |
| Amazon Polly | Old: 1M neural chars/month for 12 months; new accounts since 15 Jul 2025: $100-200 credits, free plan 6 months | Yes | Standard AWS terms | Hala, Zayd (ar-AE Gulf, neural); Zeina (MSA, standard) | Yes (Speech Marks) | Yes |
| ElevenLabs Free | 10,000 credits/month (~10 min) | No | No: non-commercial, attribution required | Saudi/UAE listed for Multilingual v2 | Yes (with-timestamps endpoint; not verified here) | Yes |
| Fish Audio | Free plan 8,000 credits/month; S2.1 Pro "free API" under fair use | No | Free plan personal use only | Not verified for Saudi | Not verified | Yes |
| Lahajati | 10,000 points/month, no card | No | Not verified | Najdi, Hijazi among "192+ dialects" | Not verified | API "mentioned" |
| Nabrah | 7,000 free credits (likely one-time) | Not stated | Not verified | Saudi dialect, 10 voices | Not stated | Yes |
| NAMAA-Saudi-TTS (HF) | Free open model / Spaces | No | No: CC BY-NC-SA 4.0 | Najdi | No | HF token optional |

## 1. Free quota size, credit card, and commercial use on monetized YouTube

### Takeaway
Only edge-tts is truly zero-cost with no account and no card, but its commercial rights are undocumented. Of the "official" free tiers, Azure F0 (0.5M chars/month) and Google Cloud (1M Chirp 3 HD chars/month) cover the ~15k chars/month workload more than 30x over; both need a cloud account (billing details). ElevenLabs, Fish Audio and the HF Saudi model forbid commercial use on free terms. The Azure F0 commercial question is genuinely unclear.

### Cited Findings
**edge-tts**
- edge-tts is a Python library + CLI that uses "Microsoft Edge's online text-to-speech service"; no key or account — [rany2/edge-tts GitHub](https://github.com/rany2/edge-tts)
- Microsoft Q&A, accepted answer by "Microsoft External Staff": "there isn't any public documentation that explicitly addresses commercial usage rights for Edge Read Aloud voices or edge-tts"; Q&A is user-to-user and "cannot offer legally binding interpretations"; recommends contacting Microsoft Legal for certainty — [Microsoft Q&A 5925556](https://learn.microsoft.com/en-au/answers/questions/5925556/commercial-use-of-edge-read-aloud-voices-via-edge)
- Third-party sites (edge-tts.com, a Chrome extension) claim output is "free to use for both personal and commercial purposes" — these are not Microsoft and carry no authority — [edge-tts.com](https://edge-tts.com/); [Chrome Web Store extension](https://chromewebstore.google.com/detail/ms-edge-tts-text-to-speec/oajalfneblkfiejoadecnmodfpnaeblh?hl=en)

**Azure AI Speech F0**
- F0 (free): Neural TTS "0.5 million characters free per month"; paid neural $15/1M chars — [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/speech/); [Bland review 2026](https://www.bland.ai/blog/azure-text-to-speech-review)
- Microsoft Q&A answer (Oct 2026) states "Only audio generated with a paid Azure tier (Standard S0) can be used commercially; the Free tier (F0) does not grant commercial usage rights", and recommends regenerating via paid tier for monetized videos; no attribution required but disclose synthetic voice — [Microsoft Q&A 6045956](https://learn.microsoft.com/en-us/answers/questions/6045956/can-i-use-azure-tts-prebuilt-neural-voices-free-f0). CAUTION: this is a Q&A forum answer, not the Product Terms; I did not find the clause in Microsoft's official terms that it relies on. Treat as unresolved.

**Google Cloud TTS**
- Monthly free usage: Chirp 3 HD 0-1M chars free, then $30/1M; WaveNet 0-4M chars free, then $4/1M — [Google Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Secondary source summarises free tier as 4M Standard, 1M WaveNet, 1M Neural2, 1M Chirp 3 HD, 100K Studio per month, plus $300 new-account credit — [TextToLab 2026](https://texttolab.com/blog/google-cloud-tts-pricing). Note conflict: official page shows WaveNet at 4M free (WaveNet now priced like Standard), TextToLab says 1M WaveNet. Prefer official page.

**Amazon Polly**
- Legacy free tier: neural 1M chars/month (speech or Speech Marks) for first 12 months; generative 100K/month. "Starting July 15, 2025, new AWS customers will receive up to $200 in AWS Free Tier credits"; free plan lasts 6 months; credits must be used within 12 months — [Amazon Polly pricing](https://aws.amazon.com/polly/pricing/)
- New-model free plan: $100 credits immediately, up to $100 more; account closes after 6 months or when credits run out; no charges on Free plan — [AWS Free Tier](https://aws.amazon.com/free/); [Rackspace explainer](https://spot.rackspace.com/blog/aws-free-tier)

**ElevenLabs**
- Free: 10k credits/month; Starter $6 — [ElevenLabs pricing](https://elevenlabs.io/pricing)
- Free audio "carries no commercial rights and must credit ElevenLabs" when published; ~10 min TTS/month — [CloudZero 2026](https://www.cloudzero.com/blog/elevenlabs-pricing/); [ColdIQ](https://coldiq.com/university/elevenlabs/elevenlabs-commercial-use)

**Fish Audio**
- "Fish Audio's free plan is for personal use only. To monetize content or use voices commercially upgrade" — [fish.audio](https://fish.audio/)
- Free plan 8,000 credits/month, no card (~7 min) — [Activepieces 2026](https://www.activepieces.com/blog/fish-audio-pricing-plans-and-api-costs-2026); [ToolColumn](https://www.toolcolumn.com/learn/is-fish-audio-free)
- Blog (Jun 2026, updated Oct 2026): S2.1 Pro "now available as a free text-to-speech API", 83 languages, "unlimited usage under a Fair Use Policy" — [Fish Audio blog](https://fish.audio/blog/s2-1-pro-free-api/). Unclear whether free-API output gets commercial rights (homepage says free = personal use).

**Arabic/Saudi-focused providers**
- Lahajati: 10,000 free points/month, no card; 600+ voices; "192+ dialects" incl. Najdi/Hijazi; API mentioned but endpoints unconfirmed — [FasihTTS comparison, checked 4 Dec 2026](https://www.fasihtts.com/en/compare/arabic-speech-api-comparison); [lahajati.ai](https://lahajati.ai/en). Pricing page lists one-time (no auto-renew) plans and a Free plan — [Lahajati pricing](https://lahajati.ai/en/pricing)
- Nabrah: Saudi-dialect TTS, 10 public voices + cloning, MP3/WAV, streaming API, "7,000 free credits to test" — [Nabrah](https://www.nabrah.ai/en/text-to-speech)
- FasihTTS (Saudi; 16 dialects incl. Najdi & Hijazi): free = 5 web samples only, API only on paid ($9.99/mo, $19 one-time pack) — [FasihTTS](https://www.fasihtts.com/en/compare/saudi-text-to-speech-tools)
- NourVoice 1,000 one-time credits; ArabyVoice sign-up credit (API "not stated"); SpeechGen 1,000 chars no signup + 3,000 chars/day for 7 days on free account; Darijat 1,500 chars free — [FasihTTS Saudi comparison](https://www.fasihtts.com/en/compare/saudi-text-to-speech-tools). (Note: FasihTTS authored these comparisons and is a competitor.)
- Sonex Labs: free Najdi TTS in-browser with no account; API $0.03125/1000 chars — [Sonex Labs](https://www.sonexlabs.com/text-to-speech/najdi-arabic)
- NAMAA-Saudi-TTS-V2 (Najdi, voice cloning, fine-tuned from SWivid/Habibi-TTS): license CC BY-NC-SA 4.0 (non-commercial) — [Hugging Face](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS-V2)

### Inferences
- For a monetized channel, the only options with clear commercial rights at $0 are the big-cloud tiers (Google, Azure paid-S0-under-free-quota is not a thing; AWS credits) — and of those Google's 1M/month Chirp 3 HD is the cleanest: it is a paid service whose first 1M chars are not billed, so normal Google Cloud service terms (commercial use allowed) should apply. Azure F0 is contested; AWS's new free plan expires after 6 months.
- edge-tts: technically excellent and free, but it uses an undocumented consumer endpoint; the risk is more "service can break / ToS for Edge" than copyright. Many YouTubers use it; no known takedowns found, but no official permission exists either.
- Saudi start-up "free points" (Lahajati 10k/month, Nabrah 7k) are probably too small or one-time for 15k chars/month, and commercial terms on free plans were not found.

### Gaps
- Could not find Microsoft's official Product Terms clause confirming/denying commercial use on F0; the Q&A answer is the only source.
- Whether Google Cloud and Azure sign-up require a credit card in Dec 2026 was not verified from an official page (historically both require a payment method for identity verification).
- Lahajati/Nabrah free-plan commercial rights and exact point-to-character conversion not found (pricing page content was not extractable in detail).
- Cartesia, Deepgram, Narakeet, ttsmaker, Speechify, MiniMax/Hailuo, Kits, Wittify, Arabic.ai, Mawdoo3, Genie, Sawt: not researched within the tool budget. Munsit lists Speechify as MSA-only with limited dialect depth — [Munsit](https://www.munsit.com/blog/lahajati-alternatives-2026-arabic-tts-platforms). OpenAI TTS is not free (per brief; not re-verified).

## 2. Which voices are genuinely Saudi/Gulf vs MSA-accented

### Takeaway
Microsoft (edge-tts/Azure) and Amazon Polly have locale-tagged Gulf voices, but these are essentially MSA reading with a regional accent; true Najdi/Hijazi dialect output comes only from Arabic-focused start-ups (Lahajati, Nabrah, FasihTTS, Sonex, SILMA, Hamsa) or the NAMAA/Habibi open models. Google offers only "ar-XA (Arabic Generic)".

### Cited Findings
- Live voice list from edge-tts 7.4.2 (run 11 Dec 2026): ar-SA-HamedNeural (M), ar-SA-ZariyahNeural (F), ar-AE-FatimaNeural/HamdanNeural, ar-KW-FahedNeural/NouraNeural, ar-QA-AmalNeural/MoazNeural, ar-BH-AliNeural/LailaNeural, ar-OM-AbdullahNeural/AyshaNeural, ar-YE-MaryamNeural/SalehNeural, plus EG, IQ, JO, LB, SY, MA, DZ, TN, LY (32 ar-* voices total) — own test via `edge-tts --list-voices` ([edge-tts](https://github.com/rany2/edge-tts))
- Polly: Zeina = Arabic (arb, MSA), standard voice only; Hala (F) and Zayd (M) = Arabic (Gulf) ar-AE, neural; Hala/Zayd are bilingual ar-AE + arb — [AWS available voices](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html); [AWS neural voices](https://docs.aws.amazon.com/polly/latest/dg/neural-voices.html); [allmodels.io](https://allmodels.io/audio/models/amazon/amazon-polly-neural)
- Google: Arabic is ar-XA only, "Arabic (Generic)"; ~23 Chirp 3 HD voices (e.g. ar-XA-Chirp3-HD-Achird, -Kore, -Fenrir) plus Standard/WaveNet ar-XA — [Google voice list](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types); [Chirp 3 HD languages](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd). SignalWire labels it "Arabic (Pseudo-Accents)" — [SignalWire](https://signalwire.com/docs/platform/voice/tts/gcloud)
- ElevenLabs lists Saudi Arabia and UAE under Arabic for Multilingual v2 but does not separate Najdi/Hijazi — [FasihTTS Saudi comparison](https://www.fasihtts.com/en/compare/saudi-text-to-speech-tools)
- Najdi/Hijazi explicit options: FasihTTS, Lahajati, NourVoice — same source. Nabrah markets "Saudi-dialect speech" — [Nabrah](https://www.nabrah.ai/en/text-to-speech). SILMA TTS v2.0 KSA for Najdi — [SILMA](https://silma.ai/saudi-tts-model). Hamsa covers Najdi, Hejazi, Southern, Northern — [Hamsa](https://tryhamsa.com/arabic-dialects/saudi-arabic/)
- SpeechGen describes 2 ar-SA voices as "Najdi & Hejazi cadence" (they are likely the Microsoft voices resold) — [SpeechGen](https://speechgen.io/en/tts-arab-saudi-arabia/)
- Open-source: NAMAA-Saudi-TTS / V2 (Najdi; based on SWivid/Habibi-TTS, an F5-TTS unified-dialect Arabic model) — [NAMAA V2](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS-V2); [Habibi paper arXiv 2601.13802](https://arxiv.org/html/2601.13802v1)

### Inferences
- In my edge-tts test, ar-SA-HamedNeural read a colloquial phrase ("بنتكلم") without error, but Microsoft ar-SA voices are generally perceived as MSA-style newsreader delivery with a Saudi accent rather than Najdi conversational prosody. I did not perform a listening test with a Saudi listener.
- For a "Saudi feel" at zero cost: edge-tts ar-SA-HamedNeural writing the script in light white-dialect/MSA is the practical choice; true Najdi at zero cost means start-up free points (small) or non-commercial open models.

### Gaps
- No independent blind listening comparison of ar-SA Microsoft vs Polly Zayd vs Gemini for Saudi authenticity was found. An "Arabic TTS Arena" leaderboard on Hugging Face exists — [Middle East AI News](https://www.middleeastainews.com/p/saudi-ai-firm-launches-community) — but I did not read its rankings.

## 3. Rate limits and API keys; does edge-tts still work in late 2026

### Takeaway
edge-tts works as of 11 Dec 2026 with version 7.4.2 (verified by a live run), after a widespread 403 outage that began ~10-13 Oct 2026 and was fixed by upgrading. It needs no key; every other service needs an API key/credential that the user can add via environment settings.

### Cited Findings
- Own test, 11 Dec 2026: `pip install edge-tts` -> 7.4.2; synthesised a 5.1 s MP3 with ar-SA-HamedNeural at rate +5% and produced per-word SRT. (In this sandbox it needed the proxy CA bundle patched into `edge_tts.network.SSL_CTX`; on a normal machine no patch is needed.)
- Oct 2026 outage: issue "Edge-tts failed. WSServerHandshakeError: 403" opened 10 Oct 2026 — [edge-tts #490](https://github.com/rany2/edge-tts/issues/490); 403 with 7.2.8 — [discussion #489](https://github.com/rany2/edge-tts/discussions/489); 403 in 7.3.1 on 14 Oct — [discussion #503](https://github.com/rany2/edge-tts/discussions/503); downstream project: "edge TTS broken since 2026-10-13: pinned edge-tts==7.2.7 (v1 Sec-MS-GEC rejected)" — [hermes-agent #140990](https://github.com/NousResearch/hermes-agent/issues/140990); video note: "Run pip install -U edge-tts. The 'upgrading won't help' advice ... is out of date" — [YouTube](https://www.youtube.com/watch?v=4s0JSLCDdgY). Earlier 403 episode Jan 2026 — [edge-tts #458](https://github.com/rany2/edge-tts/issues/458)
- edge-tts 7.2.8 retries once after a 403 with clock correction from the Date header — [discussion #489](https://github.com/rany2/edge-tts/discussions/489)
- Azure, Google, AWS, ElevenLabs, Fish, Nabrah all require keys/credentials (Google: service-account JSON or API key; AWS: access key + region; Azure: SPEECH_KEY + region) — implied by each provider's API docs cited above.

### Inferences
- edge-tts breaks periodically when Microsoft rotates its anti-abuse token (Sec-MS-GEC); always pin to latest and keep a fallback (e.g., Azure F0 with the same voice names, so swapping is trivial: same `ar-SA-HamedNeural` ids).
- No published rate limit for edge-tts; 10 short videos/month is negligible. Azure F0 has a low concurrency/transactions cap (historically 20 transactions/60 s) — not re-verified.

### Gaps
- Official current Azure F0 TPS limit, Google per-minute quota for Chirp 3 HD, and ElevenLabs free concurrency were not verified.

## 4. Minimal Python calls for top options

### Takeaway
edge-tts is a 5-line async call (or one CLI line) and returns word boundaries for captions; Azure uses the same voice names via the official SDK; Google uses `google-cloud-texttospeech` with ar-XA voices.

### Cited Findings / code (edge-tts tested live 11 Dec 2026; others are standard SDK usage, not executed here)

edge-tts CLI (tested):
```bash
pip install -U edge-tts
edge-tts --voice ar-SA-HamedNeural --rate=+5% --pitch=+0Hz -f script.txt \
  --write-media out.mp3 --write-subtitles out.srt
```
edge-tts Python with word timestamps (tested; v7 defaults to SentenceBoundary, so pass `boundary="WordBoundary"` for per-word):
```python
import asyncio, edge_tts
async def main(text):
    comm = edge_tts.Communicate(text, "ar-SA-HamedNeural", rate="+5%", pitch="+0Hz",
                                boundary="WordBoundary")
    sub = edge_tts.SubMaker()
    with open("out.mp3", "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": sub.feed(ch)  # offset/duration in 100-ns ticks, ch["text"]
    open("out.srt", "w", encoding="utf-8").write(sub.get_srt())
asyncio.run(main(open("script.txt", encoding="utf-8").read()))
```
Test output excerpt: `00:00:00,097 --> 00:00:00,680 مرحبا` / `00:00:00,692 --> 00:00:00,954 بكم` ... — [edge-tts](https://github.com/rany2/edge-tts)

Azure F0 (key via env `SPEECH_KEY`, `SPEECH_REGION`; untested here):
```python
import os, azure.cognitiveservices.speech as sdk
cfg = sdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
cfg.speech_synthesis_voice_name = "ar-SA-HamedNeural"
syn = sdk.SpeechSynthesizer(cfg, sdk.audio.AudioOutputConfig(filename="out.wav"))
syn.synthesis_word_boundary.connect(lambda e: print(e.audio_offset/1e7, e.text))
syn.speak_ssml_async('<speak version="1.0" xml:lang="ar-SA"><voice name="ar-SA-HamedNeural">'
                     '<prosody rate="+5%">النص هنا</prosody></voice></speak>').get()
```
Google Cloud (credentials via `GOOGLE_APPLICATION_CREDENTIALS`; untested here):
```python
from google.cloud import texttospeech as tts
c = tts.TextToSpeechClient()
r = c.synthesize_speech(input=tts.SynthesisInput(text="النص هنا"),
    voice=tts.VoiceSelectionParams(language_code="ar-XA", name="ar-XA-Chirp3-HD-Achird"),
    audio_config=tts.AudioConfig(audio_encoding=tts.AudioEncoding.MP3))
open("out.mp3","wb").write(r.audio_content)
```
Polly (Gulf voice Zayd, neural; `boto3.client("polly").synthesize_speech(Text=..., VoiceId="Zayd", Engine="neural", LanguageCode="ar-AE", OutputFormat="mp3")`; word timings via a second call with `OutputFormat="json", SpeechMarkTypes=["word"]`) — voice ids per [AWS neural voices](https://docs.aws.amazon.com/polly/latest/dg/neural-voices.html)

### Inferences
- Because edge-tts and Azure share voice names and SSML-ish prosody params, code can try edge-tts first and fall back to Azure F0 with minimal changes.

### Gaps
- Azure/Google/Polly snippets were not executed (no keys in this session).

## 5. Word timestamps for captions

### Takeaway
edge-tts (WordBoundary), Azure (synthesis_word_boundary event) and Polly (Speech Marks, counted within free quota) all return word-level timings; Google's support is limited; others unverified.

### Cited Findings
- edge-tts emits WordBoundary events with offset/duration/text and SubMaker writes SRT — own test 11 Dec 2026; [edge-tts](https://github.com/rany2/edge-tts)
- Polly free tier counts "speech or Speech Marks requests", i.e., word/sentence timing JSON is part of the service — [Amazon Polly pricing](https://aws.amazon.com/polly/pricing/)

### Inferences
- Azure exposes the same WordBoundary data as edge-tts (same backend).
- If a provider lacks timestamps, the user can run local forced alignment / Whisper on the generated audio to build captions.

### Gaps
- Google Cloud TTS: timepoints are available only via SSML `<mark>` + `enable_time_pointing` (v1beta1) and, to my knowledge, not for Chirp 3 HD voices — not verified from a fetched source this session.
- ElevenLabs `/with-timestamps` (character-level alignment) and Fish/Nabrah/Lahajati timestamp support not verified.
