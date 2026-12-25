# Basmala clips of the channel's reciters (since 2026-12-20)

Prayer recordings say the Basmala silently, so `quran_clip.py` puts one of these clips in front of
every recitation (`--basmala-wav films/quran_cc/basmala/<reciter>.wav`). Each clip is cut from a
Creative Commons (CC BY) video on the reciter's own YouTube channel, 48 kHz stereo, about −16 LUFS.

| file | reciter | source video (CC BY) | cut |
|---|---|---|---|
| basmala/muaiqly.wav | ماهر المعيقلي | https://www.youtube.com/watch?v=3XRs0uoPEjE (سورة العنكبوت، المصحف المرتل) | 0.15–4.95 s |
| basmala/luhaydan.wav | محمد اللحيدان | https://www.youtube.com/watch?v=50aCQ_YS-90 (سورة يوسف) | 4.25–7.15 s |
| basmala/qatami.wav | ناصر القطامي | https://www.youtube.com/watch?v=3tE-QnhutNA (سورة العصر، المصحف المرئي 1438هـ؛ chosen by the user) | 1.35–5.00 s |
| basmala/obada.wav | محمد عبادة | https://www.youtube.com/watch?v=0TIVyaqrWrg (سورة النمل، الآية ٣٠، من قناته الرسمية؛ البسملة من نص الآية) | 513.22–518.65 s |
| basmala/sobhi.wav | إسلام صبحي | https://www.youtube.com/watch?v=gKFc-02i6Jw (أذكار الصباح، من قناته الرسمية؛ البسملة بعد الاستعاذة) | 2.98–6.75 s |

`narrator.wav`: the narrator's «بسم الله الرحمن الرحيم» (Gemini TTS en-us-arlo, 5.4 s, −17 LUFS), used by quran_clip.py when the reciter has no clip here (user rule 2026-12-25).

Before 2026-12-25, a reciter with no clip here could not be used until one was added: find a CC video on his own channel
that opens a surah with an audible Basmala (his murattal), cut it, and add a row.


`sadaqa.wav`: the narrator's «صدق الله العظيم» (channel voice, Gemini TTS en-us-arlo, reverent style, 1.95 s,
−17 LUFS). `quran_clip.py` appends it after every recitation (user rule, 2026-12-20).
