# Basmala clips of the channel's reciters (since 2026-12-20)

Prayer recordings say the Basmala silently, so `quran_clip.py` puts one of these clips in front of
every recitation (`--basmala-wav films/quran_cc/basmala/<reciter>.wav`). Each clip is cut from a
Creative Commons (CC BY) video on the reciter's own YouTube channel, 48 kHz stereo, about −16 LUFS.

| file | reciter | source video (CC BY) | cut |
|---|---|---|---|
| basmala/muaiqly.wav | ماهر المعيقلي | https://www.youtube.com/watch?v=3XRs0uoPEjE (سورة العنكبوت، المصحف المرتل) | 0.15–4.95 s |
| basmala/luhaydan.wav | محمد اللحيدان | https://www.youtube.com/watch?v=50aCQ_YS-90 (سورة يوسف) | 4.25–7.15 s |

A reciter with no clip here cannot be used until one is added: find a CC video on his own channel
that opens a surah with an audible Basmala (his murattal), cut it, and add a row.

**ناصر القطامي: no clip yet.** The CC videos on @Alqtami checked so far are prayer recordings with a
silent Basmala: jICWTQC_VBo and -c-2sP76QD8 (الملك), _TTS1epr8zQ (الكهف), ika8wvdCQ1Y (الانفطار).
Until a clip is added, `quran_clip.py --reciter qatami` stops; use muaiqly or luhaydan.
