# Tools for the one-time fixes of AGENT.md 0a (started 2026-12-24)
Work folder in the runs: /home/user/fix (copy these files there). Old renders go in /home/user/old/<slug>.mp4 and <slug>_v.mp4
(Drive for films up to 26, Upload-Post `get_scheduled_post` view=preview for 27–31).
- `tl.py` project name: runs build.py with missing clips allowed and saves the timeline as name.json.
- `new.json`: shot index -> replacement clip id for every repeated clip; `crops.json`: in-point and crop of the new clips.
- `plan.py slug [--grade]`: changed ranges, neighbours, and `<slug>.segs.json`; `match.py` finds the old in-points by frame matching.
- `prep2.sh slug`: real build of both cuts, checks and snapshots; `splice.py`: renders only the changed seconds and joins them with the old render.
New recitations (Al-Luhaydan, CC BY, his own channel; cuts checked with recite_check.py): hijra 8:30 (QFexSexdtcY 155.02–172.2);
from We3Ffnn0R0M: badr 3:123 (2481.82–2492.52), qutayba 3:76–77 (1505.72–1552.8), zengi 3:160 (3263.1–3281.2), ain-jalut 3:200 (4210.35–4227.4).
abdelkader 3:134 (2639.4–2673.25), same source.
