# Open-source, locally runnable Arabic TTS (Saudi/Gulf/Najdi focus), CPU-only, as of December 2026

Research date: 2026-12-11. Scope: local open-weights TTS for short Arabic YouTube narration in a no-GPU Linux container. Every claim has a source; anything unsourced is in Gaps.

## Q1. Which models support Arabic at all, which handle Saudi/Gulf dialect, and do they need tashkeel?

### Takeaway
By late 2026 there is a real Saudi/Najdi open-model ecosystem: NAMAA-Saudi-TTS (a Chatterbox fine-tune, MIT), Wittify Fasee7-Najdi-Small (a VoxCPM2 LoRA, Apache-2.0), Habibi-TTS SAU/Unified (F5-based, NC), NAMAA-Saudi-TTS-V2 (a Habibi fine-tune) and khalidhabbash/Saudi-tts-v4 (SILMA/F5 trained on SADA22, NC). General multilingual models (Chatterbox Multilingual, VoxCPM2, SILMA TTS, MMS, Piper ar_JO, XTTS-v2) speak mostly MSA. A December 2026 paper finds that even when the text is dialectal, base Chatterbox drifts toward MSA, while base VoxCPM2 keeps the dialect much better. Tashkeel is optional for most of the newer models, but leaving it out hurts pronunciation on some of them.

### Cited Findings
**Saudi/Najdi-specific models (newest first where known)**
- NAMAA-Saudi-TTS: a Saudi Arabic TTS built on the Chatterbox Multilingual architecture, aimed at "natural Saudi dialect speech" and everyday conversation, not MSA. Its usage example loads the Chatterbox multilingual model, then swaps in the `t3_mtl23ls_v2.safetensors` weights. It has 0.5B params, F32 tensors, a demo Space (omarelshehy/NAMAA-Saudi-Voice) and 519 downloads last month. Card limitation: "Lack of tashkeel may affect pronunciation accuracy"; number normalization is weak. — [HF: NAMAA-Space/NAMAA-Saudi-TTS](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS)
- NAMAA-Saudi-TTS-V2: a voice-cloning TTS for Najdi Arabic, "fully fine-tuned from SWivid/Habibi-TTS's (Saudi) specialized checkpoint" (F5-TTS DiT v1 base). It is "Not a multi-dialect model": it gives Najdi-flavored output even for other dialects. — [HF: NAMAA-Space/NAMAA-Saudi-TTS-V2](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS-V2)
- NAMAA also keeps a "NAMAA SAUDI DIALECT HUB" collection of Saudi datasets, models and benchmarks (9 items, updated early December 2026). — [HF collection](https://huggingface.co/collections/NAMAA-Space/namaa-saudi-dialect-hub)
- Wittify Fasee7-Najdi-Small: an open Najdi (Saudi) dialect TTS trained on an in-house Najdi dataset. Its base is `openbmb/VoxCPM2` (2B) with a LoRA adapter. It "supports Arabic text with diacritics (تشكيل) to improve pronunciation". It covers Najdi only (MSA-style text may sound unnatural) and is weak on mixed Arabic/English and numbers. It sometimes repeats words; the card's fix is to raise `inference_timesteps` to 20-30 and set `cfg_value` to 2.0. For cloning it wants a clean 3-10 s Najdi reference plus an exact transcript. — [HF: Wittify/Fasee7-Najdi-Small](https://huggingface.co/Wittify/Fasee7-Najdi-Small)
- khalidhabbash/Saudi-tts-v4: a 162.7M-param F5-TTS/DiT model adapted from SILMA TTS v1. It outputs 24 kHz audio and "supports Najdi-, Hijazi-, and Khaliji-oriented text". It was trained on 104,176 Saudi-labelled clips from SADA22 (at most 8 s each, 8 passes). It needs a reference clip plus its exact transcript. The model file is 650.7 MB. Card limitation: pronunciation "may be unreliable for diacritics, uncommon names, code switching, long numbers". — [HF: khalidhabbash/Saudi-tts-v4](https://huggingface.co/khalidhabbash/Saudi-tts-v4)
- Other Saudi repos turned up in search but were not examined: AhmedEladl/saudi-tts ("Saudi Arabic dialect"); VohoAI/voho-saudi-speak-0.6b, which is a text model that rewrites formal Arabic into Najdi/Hijazi/Khaleeji, not TTS (it could serve as an MSA-to-Saudi text pre-processor). SILMA also sells a commercial, on-prem "Saudi TTS v2.0 (Najdi)" that is not open. — [HF search results: AhmedEladl/saudi-tts](https://huggingface.co/AhmedEladl/saudi-tts), [VohoAI/voho-saudi-speak-0.6b](https://huggingface.co/VohoAI/voho-saudi-speak-0.6b), [silma.ai Saudi TTS](https://silma.ai/saudi-tts-model)

**Habibi-TTS (multi-dialect, academic)**
- Habibi (arXiv 2601.13802, Jan 2026) is a unified-dialectal Arabic TTS. Its benchmark covers MSA, SAU, UAE, ALG, IRQ, EGY and MAR. It "enables robust zero-shot synthesis without text diacritization". — [arXiv 2601.13802](https://arxiv.org/html/2601.13802v1); [alphaXiv abstract](https://www.alphaxiv.org/abs/2601.13802)
- Habibi CLI dialect IDs: MSA, SAU, UAE, ALG, IRQ, EGY, MAR, OMN, TUN, LEV, SDN, LBY (the default UNK infers the dialect from the reference). The latest release is v0.1.3 (30 Nov 2026), with 399 GitHub stars. — [GitHub SWivid/Habibi-TTS](https://github.com/SWivid/Habibi-TTS)

**Multilingual models with Arabic**
- Chatterbox Multilingual (0.5B, Llama backbone) supports Arabic. v3 lists 25 languages, including 4 dialects and 6 tuned Language Pack models. — [HF ResembleAI/chatterbox](https://huggingface.co/ResembleAI/chatterbox); [Resemble blog v3](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)
- VoxCPM2 (OpenBMB): 2B params, 30 languages including Arabic, no language tag needed, 48 kHz output, voice design from a text description, and cloning. — [HF openbmb/VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)
- SILMA TTS v1: 150M params, bilingual Arabic/English, F5-TTS architecture pretrained from scratch. "Native-level fluency for Arabic Fusha/MSA". Full tashkeel support; when the input has no tashkeel it adds it automatically with CATT, and it normalizes text with NeMo. — [HF silma-ai/silma-tts](https://huggingface.co/silma-ai/silma-tts)
- Meta MMS-TTS Arabic (facebook/mms-tts-ara): a VITS model with 36.3M params, run through `transformers` VitsModel. — [HF facebook/mms-tts-ara](https://huggingface.co/facebook/mms-tts-ara)
- Piper has Arabic voices `ar_JO-kareem-low` and `ar_JO-kareem-medium` (Jordanian, single male voice). — [Piper voices mirror](https://huggingface.co/diffusionstudio/piper-voices/commit/50f6de3c5afb40402551adb29d9e08dff2ec4624); [Piper samples](https://rhasspy.github.io/piper-samples/)
- Piper has an open issue noting that adding tashkeel before input improves its Arabic. — [rhasspy/piper #733](https://github.com/rhasspy/piper/issues/733)
- A November 2026 screening found: XTTS-v2 = MSA; Fish-Speech/OpenAudio S1 = Arabic yes; OmniVoice = Arabic yes; CosyVoice 3 and Qwen3-TTS = no Arabic ("not applicable"). — [arXiv 2612.01343, Table 1](https://arxiv.org/html/2612.01343)
- A r/LocalLLaMA thread on the best local TTS notes of one recommended model (Phonon): "No Arabic though". — [Reddit r/LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/comments/1xmnepj/best_asr_tts_models_to_date_to_use_locally/)

**Dialect fidelity evidence (Egyptian study, Dec 2026; the closest available proxy for Gulf)**
- On colloquial Egyptian text, a dialect classifier labelled Chatterbox V3 outputs Egyptian 21% / 51% (two classifiers), Chatterbox V2 17% / 40%, VoxCPM2 82% / 74%, and VoxCPM2 with the reference transcript 91% / 71%. The NAMAA Egyptian Chatterbox fine-tune scored 93% / 97%. The author's informal listener check gave Chatterbox V3 0/6 sentences Egyptian. — [arXiv 2612.01343, Table 3](https://arxiv.org/html/2612.01343)
- In a blind test, 18 native listeners rated VoxCPM2 against Chatterbox V3 at 3.83 vs 1.96 on a 5-point Egyptian scale. Chatterbox V3 had the lowest CER (0.035) yet sounded the least dialectal: "right words, wrong dialect". — [arXiv 2612.01343](https://arxiv.org/html/2612.01343)
- Loading Chatterbox V3 through the older PyPI package instead of the repo raised CER from 0.035 to 0.230. — [arXiv 2612.01343, Table 3](https://arxiv.org/html/2612.01343)

### Inferences
- For Saudi narration, base Chatterbox Multilingual will probably sound MSA/Levantine even when fed Saudi text. NAMAA-Saudi-TTS (dialect-tuned Chatterbox) or a VoxCPM2-based route (base, or the Fasee7 Najdi LoRA) are the stronger bets, by analogy with the Egyptian results, which showed dialect fine-tunes and VoxCPM2 keeping the dialect.
- Piper, MMS and XTTS-v2 are MSA-only for practical purposes. None of them handles Najdi.
- A pipeline that writes the script in Saudi colloquial spelling (for example "آبي", "الحين", "بروح") suits the NAMAA, Fasee7 and Habibi SAU models. For MSA narration, SILMA TTS with automatic tashkeel is the cleanest permissive choice.

### Gaps
- No Gulf/Najdi dialect-classifier benchmark comparing these models turned up. The dialect evidence above is for Egyptian Arabic.
- Not verified as of Dec 2026, so treat as unknown: Arabic support and quality for Kokoro, OuteTTS, Spark-TTS, Orpheus multilingual, Kyutai TTS, IndexTTS, Zonos, Dia, MegaTTS3 and CosyVoice 2. Only CosyVoice 3 and Qwen3-TTS were confirmed to have no Arabic.
- ClArTTS, ArTST, SADA-based models other than Saudi-tts-v4, and "Lahgtna" Saudi models were not examined. The only Lahgtna model found (lahgtna-chatterbox-v1) is Egyptian, and in the study it had very high CER (0.442).

## Q2. CPU inference speed (RTF), RAM and model size

### Takeaway
Only small VITS-class models (Piper, MMS) are comfortably faster than real time on CPU. Chatterbox-class models (0.35-0.5B) run several times slower than real time on a laptop CPU. VoxCPM2 (2B) is about 31x slower than real time on 2 CPU threads, which makes it impractical without a GPU, and that slowness carries over to the Fasee7 Najdi LoRA built on it. F5-class models (SILMA 150M, Saudi-tts-v4 163M, Habibi) are small, but no CPU RTF figure was found for them.

### Cited Findings
- Piper (VITS, about 5-7M params at the low tier): medium voices ran at RTF 0.17-0.19 on 2 threads of a 12-core AMD EPYC VM. A community medium model ran at 0.091 RTF on 2 threads of a laptop. That is about 5-10x faster than real time. — [loudness.ai Piper ranking](https://loudness.ai/research/piper-tts-voices-ranked/); [Piper samples (param tiers)](https://rhasspy.github.io/piper-samples/)
- MMS-TTS ara: 36.3M params, F32. — [HF facebook/mms-tts-ara](https://huggingface.co/facebook/mms-tts-ara)
- Chatterbox on CPU, independent test (Ryzen 5 5625U, 6 cores, 14 GB RAM, PyTorch 2.6 CPU, float32): Nano (110M, English only) took 1.93 s of compute per second of audio, and Turbo (350M, English) took 5.39 s. Resemble's own "3x faster than realtime on 8 CPU cores" claim for Nano was not reproduced. Multilingual V3 (500M, the one with Arabic) was not tested on CPU, so expect it to be no faster than Turbo. The Nano download is 2.8 GB. — [SocialVik test, Oct/Nov 2026](https://www.socialvik.com/blog/chatterbox-tts-cpu-commercial-use)
- OmniVoice on the same laptop: 16.9 s of compute per second of audio. — [SocialVik](https://www.socialvik.com/blog/chatterbox-tts-cpu-commercial-use)
- VoxCPM2 "on two CPU threads … runs about 31 times slower than real time, so the public demo needs a GPU". On GPU it uses about 8 GB peak memory and produces 9.4 s of audio in 6.3 s. — [arXiv 2612.01343](https://arxiv.org/html/2612.01343)
- VoxCPM2 card: 2B params, bfloat16, about 8 GB VRAM, RTF about 0.30 on an RTX 4090. The listed requirements include CUDA ≥ 12.0. — [HF openbmb/VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)
- SILMA TTS: 150M params, "works well in low-resource environments", RTF about 0.12 on an RTX 4090. No CPU figure is published. — [HF silma-ai/silma-tts](https://huggingface.co/silma-ai/silma-tts)
- Saudi-tts-v4: 162.7M params, 650.7 MB safetensors. The device order is CUDA, then MPS, then CPU, and `--device cpu` is supported. — [HF khalidhabbash/Saudi-tts-v4](https://huggingface.co/khalidhabbash/Saudi-tts-v4)
- NAMAA-Saudi-TTS: 0.5B params, F32. The card shows `device = "cpu"` as an option. — [HF NAMAA-Space/NAMAA-Saudi-TTS](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS)

### Inferences
- A 60-second YouTube Short narration would take roughly 10 s on Piper and a few seconds on MMS. On a Chatterbox-based model (NAMAA-Saudi-TTS), by extrapolation from Turbo's 5.39x, expect very roughly 5-10 minutes. On VoxCPM2 or Fasee7 at about 31x, expect about 30 minutes on 2 threads, less with more cores. Short narration makes even the slow models usable as overnight or batch jobs.
- F5-based models (SILMA, Saudi-tts-v4, Habibi) need about 16-32 flow-matching steps over the whole utterance, so they are probably slower than real time on CPU but tolerable for short clips. This is unmeasured; benchmark before committing.
- RAM: expect roughly 2-4 GB for 0.15-0.5B models in F32 and about 8+ GB for VoxCPM2 in F32 on CPU. This is an estimate from parameter counts, not measured.

### Gaps
- No published CPU RTF found for Chatterbox Multilingual (Arabic), SILMA TTS, Habibi, Saudi-tts-v4 or MMS-ara.
- No measured RAM figures for any candidate on CPU.

## Q3. License: is commercial use (YouTube monetization) allowed?

### Takeaway
Commercially safe weights: Chatterbox Multilingual (MIT, but retired and unmaintained since August 2026), NAMAA-Saudi-TTS (MIT, though its training data is undocumented), VoxCPM2 (Apache-2.0), Fasee7-Najdi-Small (Apache-2.0), SILMA TTS (Apache-2.0), and the non-Saudi Habibi specialized models (Apache-2.0). Non-commercial: anything trained on SADA, including the Habibi SAU/UAE/Unified models (CC-BY-NC-SA-4.0), Saudi-tts-v4 (CC-BY-NC-SA-4.0) and, by inheritance, NAMAA-Saudi-TTS-V2. Also non-commercial: MMS (CC-BY-NC-4.0), XTTS-v2 (CPML), Fish-Speech/OpenAudio (CC-BY-NC-SA), F5-TTS base weights (CC-BY-NC) and OmniVoice (CC-BY-NC). Piper ar_JO kareem is risky because it was fine-tuned from the non-commercial Lessac voice.

### Cited Findings
- Habibi license: "The unified, SAU, and UAE models are licensed under CC-BY-NC-SA-4.0, restricted by SADA and Mixat. The rest specialized models (ALG, EGY, IRQ, MAR, MSA) are released under Apache 2.0." The code is MIT. — [GitHub SWivid/Habibi-TTS](https://github.com/SWivid/Habibi-TTS)
- Saudi-tts-v4 weights are CC BY-NC-SA 4.0. Its upstream SILMA TTS is Apache-2.0 and F5-TTS code is MIT; SADA22 is attributed to SDAIA and the Saudi Broadcasting Authority. — [HF khalidhabbash/Saudi-tts-v4](https://huggingface.co/khalidhabbash/Saudi-tts-v4)
- NAMAA-Saudi-TTS is MIT, "allowing both research and commercial usage with proper attribution". — [HF NAMAA-Space/NAMAA-Saudi-TTS](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS)
- The same paper's caution, made about NAMAA-Egyptian-TTS and lahgtna-chatterbox: these MIT Chatterbox fine-tunes "do not document their training data, so their provenance cannot be checked". It also warns that "a permissive label on the Hub is not evidence": VoiceTut-TTS is tagged Apache-2.0 but its OmniVoice parent is CC-BY-NC. — [arXiv 2612.01343, §3](https://arxiv.org/html/2612.01343)
- Fasee7-Najdi-Small is Apache-2.0, "consistent with the base VoxCPM2 model". — [HF Wittify/Fasee7-Najdi-Small](https://huggingface.co/Wittify/Fasee7-Najdi-Small)
- VoxCPM2: "Apache-2.0 license, free for commercial use". — [HF openbmb/VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)
- SILMA TTS: code MIT, model weights Apache-2.0, "research and commercial use". — [HF silma-ai/silma-tts](https://huggingface.co/silma-ai/silma-tts)
- MMS-TTS ara: "licensed as CC-BY-NC 4.0". — [HF facebook/mms-tts-ara](https://huggingface.co/facebook/mms-tts-ara)
- License table (Nov 2026): VoxCPM2 Apache-2.0; Chatterbox Multilingual V2/V3 MIT; OmniVoice CC-BY-NC (code Apache-2.0); Habibi CC-BY-NC-SA; F5-TTS CC-BY-NC; XTTS-v2 Coqui CPML (non-commercial); Fish-Speech/OpenAudio S1 CC-BY-NC-SA; CosyVoice 3 and Qwen3-TTS Apache-2.0 but without Arabic. — [arXiv 2612.01343, Table 1](https://arxiv.org/html/2612.01343)
- Chatterbox: "As of August 2026, Chatterbox is retired research and is no longer maintained. The code stays public as an archive under the MIT license". The code and the Nano, Turbo and Multilingual weights are MIT. Every output carries Resemble's Perth watermark, with no setting to turn it off. Recommendation: pin `pip install git+https://github.com/resemble-ai/chatterbox.git@5de7a54` and keep a local copy of the weights. — [GitHub resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox); [SocialVik](https://www.socialvik.com/blog/chatterbox-tts-cpu-commercial-use)
- Piper: of 177 official voice files, 76 were fine-tuned from the Lessac voice, "whose recordings are licensed for non-commercial use". `ar_JO-kareem-low` and `ar_JO-kareem-medium` are both listed as "Built on the Lessac voice" and excluded from the commercially safe set. — [loudness.ai Piper ranking](https://loudness.ai/research/piper-tts-voices-ranked/)

### Inferences
- For a monetized YouTube channel with a Saudi voice, the cleanest license path is Fasee7-Najdi-Small (Apache, but slow on CPU) or NAMAA-Saudi-TTS (MIT, but data provenance is undocumented and the base Chatterbox is retired). Habibi SAU and Saudi-tts-v4 sound purpose-built, but SADA makes them non-commercial.
- Labelled licenses on community fine-tunes should be checked against the parent model and the training data before monetizing.
- This is not legal advice. CC-BY-NC is generally read as excluding ad-monetized content.

### Gaps
- The license label of NAMAA-Saudi-TTS-V2 was not read directly. It is presumed NC because its Habibi SAU parent is CC-BY-NC-SA-4.0.
- The SADA22 dataset's own license text was not checked; this note relies on Habibi's statement that SADA restricts it.

## Q4. Voice cloning support (reference audio)

### Takeaway
Nearly all the modern candidates clone from a short reference: Chatterbox / NAMAA-Saudi-TTS, VoxCPM2 / Fasee7, SILMA, Habibi, Saudi-tts-v4. Most get better results when given the reference's exact transcript. Piper and MMS do not clone.

### Cited Findings
- NAMAA-Saudi-TTS: `model.generate(text, language_id="ar", audio_prompt_path="reference_saudi.wav")` for voice and style transfer. — [HF NAMAA-Saudi-TTS](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS)
- Fasee7: clean Najdi reference of 3-10 s plus an exact transcript. — [HF Fasee7](https://huggingface.co/Wittify/Fasee7-Najdi-Small)
- VoxCPM2: basic cloning with `reference_wav_path`. "Ultimate cloning" adds `prompt_wav_path` and `prompt_text` (the transcript). It can also design a voice from a parenthetical description without any reference. — [HF VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)
- In the Egyptian study, almost all of BA's gain over plain VoxCPM2 (CER 0.060 to 0.029, similarity 0.710 to 0.768) traced to the automatic reference transcript. — [arXiv 2612.01343](https://arxiv.org/html/2612.01343)
- SILMA: clones from less than 8 s of reference audio. `ref_text` can be None, in which case the reference is auto-transcribed. — [HF silma-tts](https://huggingface.co/silma-ai/silma-tts)
- Saudi-tts-v4: a clean mono reference of about 5-12 s plus a verbatim Arabic transcript. Output identity depends heavily on the reference. — [HF Saudi-tts-v4](https://huggingface.co/khalidhabbash/Saudi-tts-v4)
- Habibi: `--ref_audio`, `--ref_text`, `--gen_text`, plus an optional `--dialect SAU`. — [GitHub Habibi-TTS](https://github.com/SWivid/Habibi-TTS)

### Inferences
- To clone a consented Saudi narrator, record 5-12 s of clean Najdi speech and its exact transcript, then use it with NAMAA-Saudi-TTS (audio only) or VoxCPM2/Fasee7 (audio plus transcript). For a single fixed narrator over many videos, LoRA fine-tuning VoxCPM2 on 5-10 minutes of audio is also possible, but it needs a GPU to train. — [HF VoxCPM2 fine-tuning section](https://huggingface.co/openbmb/VoxCPM2)

### Gaps
- No Saudi-specific speaker-similarity numbers were found.

## Q5. Exact pip install and minimal Python call for the top candidates

### Takeaway
The commands below are copied from the official cards, with CPU adaptations noted. The top picks for this use case are: (1) NAMAA-Saudi-TTS (Saudi, MIT); (2) SILMA TTS (MSA, Apache, small); (3) VoxCPM2 / Fasee7 (best dialect fidelity, Apache, but slow on CPU); (4) Piper ar_JO (fast, MSA, license risk); (5) Habibi SAU (Saudi, NC only, for testing).

### Cited Findings
**1) NAMAA-Saudi-TTS (Chatterbox Multilingual + Saudi T3 weights)** — [HF card](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS); install pin from [SocialVik](https://www.socialvik.com/blog/chatterbox-tts-cpu-commercial-use)
```bash
pip install git+https://github.com/resemble-ai/chatterbox.git@5de7a54   # repo, not PyPI (PyPI 0.1.7 is older); torch CPU build
```
```python
import torchaudio as ta
from huggingface_hub import snapshot_download
from safetensors.torch import load_file
from chatterbox import mtl_tts
device = "cpu"
ckpt = snapshot_download("NAMAA-Space/NAMAA-Saudi-TTS")
model = mtl_tts.ChatterboxMultilingualTTS.from_pretrained(device=device)
model.t3.load_state_dict(load_file(f"{ckpt}/t3_mtl23ls_v2.safetensors", device=device))
model.t3.to(device).eval()
wav = model.generate("أنا الحين بروح الشغل وإذا رجعت بمرّ البقالة", language_id="ar",
                     audio_prompt_path="saudi_ref.wav")  # optional
ta.save("out.wav", wav, model.sr)
```
- Warning: SocialVik found that the PyPI `chatterbox-tts` 0.1.7 predates newer features, and the arXiv study measured much worse Arabic CER through the PyPI loader (0.230 vs 0.035). Use the GitHub repo. — [SocialVik](https://www.socialvik.com/blog/chatterbox-tts-cpu-commercial-use); [arXiv 2612.01343](https://arxiv.org/html/2612.01343)

**2) SILMA TTS (MSA/English, Apache-2.0)** — [HF card](https://huggingface.co/silma-ai/silma-tts)
```bash
apt-get install -y ffmpeg && pip install silma-tts
```
```python
from silma_tts.api import SilmaTTS
tts = SilmaTTS()
wav, sr, spec = tts.infer(ref_file="ref.wav", ref_text=None,  # None = auto-transcribe
                          gen_text="مرحباً بكم في قناتنا", file_wave="out.wav", seed=None, speed=1)
```

**3) VoxCPM2 (base, Apache-2.0) / Fasee7-Najdi-Small LoRA** — [HF VoxCPM2](https://huggingface.co/openbmb/VoxCPM2); [HF Fasee7](https://huggingface.co/Wittify/Fasee7-Najdi-Small)
```bash
pip install voxcpm   # card lists Python>=3.10, PyTorch>=2.5, CUDA>=12 (CPU possible but ~31x slower than real time)
```
```python
from voxcpm import VoxCPM
import soundfile as sf
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
wav = model.generate(text="هلا والله، اليوم بنحكي لكم قصة", prompt_wav_path="ref.wav",
                     prompt_text="<exact transcript>", reference_wav_path="ref.wav",
                     cfg_value=2.0, inference_timesteps=10)
sf.write("out.wav", wav, model.tts_model.sample_rate)
```
- Fasee7's LoRA loading is shown only in a Colab notebook linked from its card. The exact LoRA-load call was not captured here.

**4) Piper ar_JO-kareem (fast, MSA, single male voice)**
- The voices are on the rhasspy piper-voices hub and the sherpa-onnx mirror (csukuangfj/vits-piper-ar_JO-kareem-medium). — [HF mirror](https://huggingface.co/csukuangfj/vits-piper-ar_JO-kareem-medium); [Piper 2026 guide](https://www.cekura.ai/discover/piper-tts)

**5) Habibi-TTS (Saudi dialect, non-commercial)** — [GitHub](https://github.com/SWivid/Habibi-TTS)
```bash
pip install habibi-tts
habibi-tts_infer-cli --ref_audio ref.wav --ref_text "<transcript>" --gen_text "<Saudi text>" --dialect SAU
```

**6) MMS-TTS ara (tiny, MSA, non-commercial)** — [HF card](https://huggingface.co/facebook/mms-tts-ara)
```python
from transformers import VitsModel, AutoTokenizer; import torch, scipy
m = VitsModel.from_pretrained("facebook/mms-tts-ara"); t = AutoTokenizer.from_pretrained("facebook/mms-tts-ara")
with torch.no_grad(): w = m(**t("مرحبا بكم", return_tensors="pt")).waveform
scipy.io.wavfile.write("out.wav", rate=m.config.sampling_rate, data=w.squeeze().numpy())
```

### Inferences
- `voxcpm` lists CUDA in its requirements. Installing in a CPU container probably needs the CPU PyTorch wheel installed first (`pip install torch --index-url https://download.pytorch.org/whl/cpu`). Not verified.
- `snapshot_download` plus the Chatterbox base model means roughly 3 GB or more of downloads on first run. This is extrapolated from the 2.8 GB Nano download, not measured for Multilingual.

### Gaps
- None of these commands was executed in this environment, so install success on Python 3.11-3.13 CPU is unverified.
- The exact Piper Python API in the current piper1-gpl / piper-tts 2026 build was not captured.

## Q6. User quality reports for Arabic

### Takeaway
Published, structured Arabic quality evidence is thin. The strongest is the December 2026 Egyptian-dialect bake-off (classifiers plus 18 native listeners). NAMAA and Fasee7 document their own failure modes: tashkeel, numbers, repetition. Reddit offers little Arabic-specific signal.

### Cited Findings
- Egyptian bake-off: Chatterbox V3 has the best intelligibility but is the least dialectal. VoxCPM2 and the NAMAA Chatterbox fine-tune keep the dialect. lahgtna-chatterbox-v1 had CER 0.442 (very poor). DNSMOS ranged 3.35-3.66 across systems. — [arXiv 2612.01343](https://arxiv.org/html/2612.01343)
- Self-reported issues: NAMAA-Saudi-TTS has tashkeel and number normalization problems; Fasee7 has repetition, mixed-text and number problems, and has likely forgotten its non-Arabic languages; Saudi-tts-v4 has trouble with diacritics, names, code switching and long numbers. — [NAMAA card](https://huggingface.co/NAMAA-Space/NAMAA-Saudi-TTS); [Fasee7 card](https://huggingface.co/Wittify/Fasee7-Najdi-Small); [Saudi-tts-v4 card](https://huggingface.co/khalidhabbash/Saudi-tts-v4)
- Habibi reports WER from two ASR systems plus dialect, speaker and naturalness MOS, and benchmarks against ElevenLabs Eleven v3. — [GitHub Habibi-TTS](https://github.com/SWivid/Habibi-TTS)
- An older r/LocalLLaMA thread asks "Best Models for Arabic tts", which shows ongoing demand, but its content was not retrieved. — [Reddit](https://www.reddit.com/r/LocalLLaMA/comments/1m6nbb7/best_models_for_arabic_tts_and_audio_enhancement/)

### Inferences
- Expect to post-process Saudi scripts by spelling out numbers in Saudi colloquial words and avoiding English code-switching. Optionally add tashkeel for MSA lines (SILMA does this automatically). Generate 2-3 takes and pick the best, since VoxCPM2's card itself recommends multiple runs for style control.

### Gaps
- No Gulf/Najdi native-listener evaluation of any open model was found.
- No HF discussion threads were read for NAMAA-Saudi-TTS (4 discussions) or Fasee7 (1 discussion).
- Kokoro, Kyutai, Orpheus, Spark, IndexTTS, Zonos, Dia and MegaTTS3 Arabic user reports were not researched.
