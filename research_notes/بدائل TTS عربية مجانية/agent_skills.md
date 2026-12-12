# Agent skills, MCP servers and plugins for free / open-source TTS voiceover (Arabic focus)

Research date: 2026-12-11. Method: `npx skills find` queries against the skills.sh registry (tts, edge-tts, voiceover, kokoro, chatterbox, piper, arabic, arabic-tts, "text to speech", narration, "voice clone"), skills.sh pages, glama/mcp.so/mcpservers listings, GitHub READMEs via WebFetch, the locally installed stickman, media-use (HyperFrames) and Remotion skills, and a live hands-on test of edge-tts in this container. Note: the GitHub API was blocked in this session, so star counts come from skills.sh / GitHub page fetches, not the API, and several last-commit dates could not be read.

## Q1. What exists: name, URL, popularity, engine, Arabic, license

### Takeaway
There is no Arabic-specific TTS skill or MCP server in the skills.sh registry (`npx skills find arabic-tts` returns "No skills found"). The only free engine with good, ready-made Arabic coverage that existing skills wrap is Microsoft Edge neural TTS via the `edge-tts` package: 32 Arabic voices across 16 dialects, including Tunisian (ar-TN-HediNeural, ar-TN-ReemNeural). Kokoro, the engine the stickman and HyperFrames skills use for their "free built-in voice", has no Arabic.

### Cited Findings

**Registry search results (skills.sh, via `npx skills find`, install counts as of 2026-12-11)**
- `aahl/skills@edge-tts`: 9.8K installs, the most-installed free TTS skill. Wraps Microsoft Edge neural TTS through `uvx edge-tts`, with rate/volume/pitch control and SRT subtitles (`--write-subtitles`). Repo has 166 GitHub stars. Arabic and license are not stated on the page. Install: `npx skills add https://github.com/aahl/skills --skill edge-tts`. Source: [skills.sh/aahl/skills/edge-tts](https://skills.sh/aahl/skills/edge-tts)
- Other edge-tts skills, all small: `xianyu110/ecommerce-video-skills@ai-voiceover-edge-tts` (98 installs), `skills.volces.com@edge-tts` (70), `skills.volces.com@edge-tts-uvx` (53), `the-qai-lab/qai-video-skills@edge-tts-remotion` (53), `lirrensi/agent-sommelier@edge-tts` (39), `openclaw/skills@edge-tts` (25), `lisniuse/edge-tts@edge-tts` (22). Source: `npx skills find edge-tts` output; [skills.sh](https://skills.sh/aahl/skills/edge-tts)
- `the-qai-lab/qai-video-skills@edge-tts-remotion`: built for Remotion. It adds edge-tts narration (MP3 plus optional SRT) to Remotion compositions with no API key. 53 installs, 1 star, first seen 2026-08-26, passed Gen Agent Trust Hub, Socket and Snyk audits. Install: `npx skills add https://github.com/the-qai-lab/qai-video-skills --skill edge-tts-remotion`. Source: [skills.sh](https://skills.sh/the-qai-lab/qai-video-skills/edge-tts-remotion)
- `clawdbot/skills@edge-tts`: uses the `node-edge-tts` npm package. No install count shown, license not stated. Install: `npx skills add https://github.com/clawdbot/skills --skill edge-tts`. Source: [skills.sh](https://skills.sh/clawdbot/skills/edge-tts)
- `openclaw/openclaw@sherpa-onnx-tts`: offline local TTS through the sherpa-onnx CLI. 3.2K installs in search (the page says about 5.4K). It downloads a runtime and a voice model into `~/.openclaw/tools/sherpa-onnx-tts/` and writes paths into `~/.openclaw/openclaw.json`, so it is OpenClaw-specific. The page does not name the voice family or languages. Audits: Gen Agent Trust Hub pass, Socket pass, Snyk **fail**. Source: [skills.sh](https://skills.sh/openclaw/openclaw/sherpa-onnx-tts)
- `biggora/claude-plugins-registry@text-to-speech`: 13 installs. Covers Kokoro ONNX, gTTS and edge-tts, and claims "131+ languages via espeak-ng". Source: [skills.sh](https://skills.sh/biggora/claude-plugins-registry/text-to-speech); search snippet [claude-plugins.dev](https://claude-plugins.dev/skills/@biggora/claude-plugins-registry/text-to-speech)
- Kokoro skills: `calesthio/generative-media-skills@kokoro-tts` (333 installs), `101-skills/superpowers@text-to-speech` (370), `jamdotdev/skills@add-voiceover` (334), `martinholovsky/claude-skills-generator@text-to-speech` (244), `captjt/skill-tts@tts` (212), `iamaanahmad/agents-video-editing-skills@voiceover-tts` (210). Source: `npx skills find kokoro` output
- `wickdninja/tts`: Kokoro-first narration skill (files, URLs, PDFs). Local, offline, no API key, with an optional Gemini flag. Source: [github.com/wickdninja/tts](https://github.com/wickdninja/tts) (search snippet)
- Chatterbox skills: `calesthio/generative-media-skills@resemble-chatterbox` (288 installs) covers both local `pip install chatterbox-tts` and Resemble's paid hosted API. Smaller ones include `petehaughie/chatterbox-mcp@chatterbox-mcp` (2 installs). Sources: [skills.sh](https://skills.sh/calesthio/generative-media-skills/resemble-chatterbox); `npx skills find chatterbox`
- Piper skills are almost absent: `seckatie/katies-ai-skills@piper` (17 installs) and `sammcj/agentic-coding@piper-tts-training` (67, for training rather than using voices). Source: `npx skills find piper`
- Popular but paid or cloud-key skills, for context: `elevenlabs/skills@text-to-speech` (29.4K), `openai/skills@speech` (4.2K), `noizai/skills@tts` (4.5K), `qianwen-ai/qianwen-ai@qianwen-audio-tts` (6.8K), `mengto/skills@elevenlabs-tts` (2.5K), `openmontageinc/openmontage@text-to-speech` (2.3K), `openmontageinc/openmontage@azure-text-to-speech` (1.7K). Source: `npx skills find tts` / `"text to speech"` / `voiceover`
- Searching `arabic` returns only writing, RTL and design skills (for example `jamalmohafil/claude-skills@arabic-design` with 454 installs, and `sudadom/arabic-motion-graphics-skill@arabic-motion-graphics` with 58). None is a TTS skill. Source: `npx skills find arabic`

**Edge TTS Arabic coverage, verified hands-on**
- `edge-tts` 7.4.2 (license `LGPL-3.0-only AND MIT`) lists 32 Arabic neural voices, one male and one female for each of AE, BH, DZ, EG, IQ, JO, KW, LB, LY, MA, OM, QA, SA, SY, TN and YE. Tunisian: `ar-TN-HediNeural` (male) and `ar-TN-ReemNeural` (female). Saudi: `ar-SA-HamedNeural` and `ar-SA-ZariyahNeural`. Egyptian: `ar-EG-SalmaNeural` and `ar-EG-ShakirNeural`. Source: local run of `edge-tts --list-voices` and `pip show edge-tts`, 2026-12-11
- A test line synthesized with `ar-TN-HediNeural` produced a 16.7 KB MP3 and an SRT with a timed cue (00:00:00,100 to 00:00:02,762). No API key was needed. Behind this container's TLS proxy it only worked once the proxy CA was added to the venv's certifi bundle. Source: local test, 2026-12-11

**Edge-TTS MCP servers**
- `s-n-n/edge-tts-mcp`: MIT, 1 star, 1 fork, 11 commits. Tools: `speak`, `list_available_voices` (filterable by language), `get_config`. Python 3.10+, with ffmpeg or mpv recommended on Linux. Claims "300+ voices in 50+ languages" and documents Claude Code `.mcp.json` setup (`pip install mcp-edge-tts`, or clone plus `pip install -e .`). Arabic is not mentioned, but it uses the same Edge voice list. Source: [github.com/s-n-n/edge-tts-mcp](https://github.com/s-n-n/edge-tts-mcp); [PyPI mcp-edge-tts](https://pypi.org/project/mcp-edge-tts/)
- `yuiseki/edge_tts_mcp_server`: Python, pip-installable, can also run as FastAPI. Created April 2025 and last pushed the same month, so it is likely abandoned. Sources: [glama.ai](https://glama.ai/mcp/servers/@yuiseki/edge_tts_mcp_server/tree); [mcp.so](https://mcp.so/server/edge_tts_mcp_server/yuiseki)
- `Hwenyi/edge-tts-mcp`: TypeScript on Bun, MIT, can save audio. Source: [lobehub](https://lobehub.com/en/mcp/hwenyi-edge-tts-mcp)
- `redstoneleo` Edge TTS MCP: Gradio-based, and its SSE endpoint is marked deprecated. Source: [lobehub](https://lobehub.com/mcp/redstoneleo-edge-tts-mcp-server)
- Other PyPI packages: `edge-tts-mcp` and `saitrogen-edge-tts-mcp`. Sources: [PyPI edge-tts-mcp](https://pypi.org/project/edge-tts-mcp/); [PyPI saitrogen-edge-tts-mcp](https://pypi.org/project/saitrogen-edge-tts-mcp/)

**Kokoro / Piper / other local MCP servers**
- Soliloquy (`soliloquy-tts`): a Kokoro-82M MCP server for Claude Code, added with `claude mcp add`. macOS only (uses `afplay`), about 2 GB of dependencies. Source: [PyPI soliloquy-tts](https://pypi.org/project/soliloquy-tts/0.2.6/)
- Kokoro MCP servers: `ross-sec/kokoro_mcp_server` (npx, stdio/SSE), `giannisanni/kokoro-tts-mcp`, `hammeiam/koroko-speech-mcp`, and the Kokoro/OpenAI "MCP TTS Server". Sources: [mcpservers.org ross-sec](https://mcpservers.org/de/servers/ross-sec/kokoro_mcp_server); [mcpservers.org giannisanni](https://mcpservers.org/ko/servers/giannisanni/kokoro-tts-mcp); [mcpservers.org hammeiam](https://mcpservers.org/en/servers/hammeiam/koroko-speech-mcp); [mcp.so](https://mcp.so/servers/mcp_tts_server)
- Piper MCP servers: `OnyxFalcon/piper-tts-mcp` and a CryptoDappDev variant (both Docker, `speak` tool playing to speakers), plus `invisibleacropolis-ops/mcptts` (`uv run mcp-tts --server`). These are built to play speech aloud rather than produce voiceover files. Sources: [glama OnyxFalcon](https://glama.ai/mcp/servers/OnyxFalcon/piper-tts-mcp); [glama](https://glama.ai/mcp/servers/qw41q21hvu); [lobehub](https://lobehub.com/ko/mcp/invisibleacropolis-ops-mcptts)
- `blacktop/mcp-tts`: multi-backend (macOS `say`, ElevenLabs, Gemini, OpenAI). Installs as a Claude Code plugin with `claude plugin marketplace add blacktop/mcp-tts`. Its free backend is macOS-only. Source: [README](https://raw.githubusercontent.com/blacktop/mcp-say/HEAD/README.md); [mcpservers.org](https://mcpservers.org/fr/servers/blacktop/mcp-tts)
- Cheema Text-to-Voice MCP: local, no key, 5 voices (EN/DE/FR/ES), no Arabic. Source: [mcpservers.org](https://mcpservers.org/es/servers/muhammadtayyabilyas/cheema-text-to-voice-mcp-server)
- `text-to-speech-mcp`: Windows SAPI. Arabic only if an Arabic Windows voice is installed. Source: [PyPI](https://pypi.org/project/text-to-speech-mcp)
- Arabic-oriented hosted MCPs, not confirmed free: EasyVoice (66 voices in 9 languages including Arabic; free trial with no sign-up, Pro $9.99/month) and Moknah (Arabic with automatic tashkeel; pricing not found). Sources: [EnterpriseDNA EasyVoice](https://enterprisedna.co/directories/mcp/easyvoice-text-to-speech); [mcpbundles Moknah](https://www.mcpbundles.com/skills/moknah-mcp-230399d543)

**ElevenLabs MCP (free tier, not open source)**
- `elevenlabs/elevenlabs-mcp`: 1.6k stars, MIT, needs `ELEVENLABS_API_KEY`, free tier of 10k credits per month. The repo is now archived and "deprecated in favor of the ElevenLabs hosted MCP server" at `https://api.elevenlabs.io/v1/mcp` (OAuth). Source: [github.com/elevenlabs/elevenlabs-mcp](https://github.com/elevenlabs/elevenlabs-mcp)

**Bundled "free built-in voice" in video skills**
- Stickman skill (installed locally): its "free built-in open-source voiceover" is Kokoro-82M via `kokoro-onnx` (`scripts/tts.py`). CPU only, about a 350 MB model download, no key. Kokoro weights are Apache-2.0, `kokoro-onnx` is MIT, and espeak-ng is GPL-3.0 as a separate component. The language map covers en-us, en-gb, hi, es, fr-fr, it, ja, pt-br and cmn, with **no Arabic**. Source: local file `/root/.claude/skills/stickman/references/free-voice.md` and `/root/.claude/skills/stickman/scripts/tts.py`
- HyperFrames `media-use` (`heygen-com/hyperframes@media-use`, 1.8M installs; `hyperframes-media`, 141.7K): `npx hyperframes tts` synthesizes locally with Kokoro-82M (54 voices) as the always-available fallback, after HeyGen voices (which need sign-in). Valid `--lang` codes are en-us, en-gb, es, fr-fr, hi, it, pt-br, ja and zh, so there is **no Arabic**. Sources: [skills.sh media-use](https://skills.sh/heygen-com/hyperframes/media-use); local file `.../media-use/skills/media-use/audio/references/tts.md`
- Remotion's official agent skill (`remotion-markup/voiceover.md`) defaults to ElevenLabs (`ELEVENLABS_API_KEY`, `eleven_multilingual_v2`). It says users "may substitute any TTS service that can produce an audio file", then sizes the composition with `calculateMetadata`. Remotion ships no free TTS guidance. Its docs page on `@remotion/elevenlabs` covers converting ElevenLabs speech-to-text output into captions, not TTS. Sources: local Remotion plugin `skills/remotion-markup/voiceover.md`; [remotion.dev/docs/elevenlabs](https://www.remotion.dev/docs/elevenlabs)
- Community ElevenLabs+Remotion skill: `maartenlouis/elevenlabs-remotion-skill` (needs an API key). Source: [skills.sh](https://skills.sh/maartenlouis/elevenlabs-remotion-skill)

**Open-source engines with Arabic (no skill wrapper of note)**
- Piper has an Arabic voice, `ar_JO/kareem` (medium; the Piper repo also has a low variant), 22.05 kHz, single speaker, needing Piper 1.5+. The dataset license says "See URL" (github.com/AliMokhammad/arabicttstrain), so the license is unclear. Source: [HF model card](https://huggingface.co/rhasspy/piper-voices/raw/main/ar/ar_JO/kareem/medium/MODEL_CARD)
- Chatterbox Multilingual (MIT, 28.7k stars) lists Arabic (ar) among 23+ languages. Every output carries Resemble's PerTh watermark. The README says that **as of August 2026 Chatterbox is retired and no longer maintained**. Nano runs on CPU at about 3x realtime on 8 cores. Source: [github.com/resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox)

### Inferences
- For Arabic, the practical free choices are: (1) any edge-tts skill or MCP server, used with an `ar-*` voice name; (2) Chatterbox Multilingual locally, unmaintained and watermarked; (3) Piper `ar_JO-kareem`, robotic quality and an unclear dataset license.
- Every Kokoro-based "free voice" (stickman, HyperFrames, wickdninja/tts, the Kokoro MCPs) cannot do Arabic. Kokoro-82M covers only the 9 language codes above.

### Gaps
- Exact last-commit dates and star counts for most small repos (GitHub API blocked in this session).
- Arabic quality of Piper kareem and Chatterbox was not listened to or benchmarked.
- Licenses of the aahl, clawdbot and the-qai-lab skill repos were not visible on skills.sh.
- smithery.ai and the official MCP registry were not queried directly. Coverage came through glama, mcp.so, mcpservers.org and lobehub listings.

## Q2. How each is installed and what it requires

### Takeaway
Skills install with `npx skills add <repo> --skill <name>`, which copies a SKILL.md folder into the agent's skills directory (equivalent to cloning it into `~/.claude/skills`). MCP servers install with pip/uvx and a `.mcp.json` or `claude mcp add` entry. Edge-TTS needs only Python and internet. Kokoro and Piper need a model download but no GPU. Chatterbox benefits from a GPU.

### Cited Findings
- edge-tts skills: `npx skills add https://github.com/aahl/skills --skill edge-tts`. The tool then runs through `uvx edge-tts` (needs `uv`), with no key, no GPU and no Docker, but it does need internet to reach Microsoft's speech endpoint (speech.platform.bing.com). Sources: [skills.sh aahl](https://skills.sh/aahl/skills/edge-tts); local test
- edge-tts-remotion: `npx skills add https://github.com/the-qai-lab/qai-video-skills --skill edge-tts-remotion`, needs Python edge-tts and gives MP3 + SRT. Source: [skills.sh](https://skills.sh/the-qai-lab/qai-video-skills/edge-tts-remotion)
- s-n-n/edge-tts-mcp: `pip install mcp-edge-tts`, then a `.mcp.json` entry running `python -m mcp_edge_tts`. Python 3.10+, ffmpeg/mpv on Linux. Source: [GitHub](https://github.com/s-n-n/edge-tts-mcp)
- sherpa-onnx-tts: `npx skills add https://github.com/openclaw/openclaw --skill sherpa-onnx-tts`, then downloads an OS runtime and a model, with config in `~/.openclaw/openclaw.json` (OpenClaw-oriented). Source: [skills.sh](https://skills.sh/openclaw/openclaw/sherpa-onnx-tts)
- Stickman free voice: `pip install kokoro-onnx` (Python 3.10 to 3.13) plus a roughly 350 MB model, CPU at about 0.8 s per second of speech on 2 cores. Source: local `free-voice.md`
- Soliloquy (Kokoro MCP): `claude mcp add`, macOS only, about 2 GB. Source: [PyPI](https://pypi.org/project/soliloquy-tts/0.2.6/)
- Piper MCPs: Docker, with Piper on localhost:5000 and Python 3.12+. Source: [glama](https://glama.ai/mcp/servers/qw41q21hvu)
- blacktop/mcp-tts: `claude plugin marketplace add blacktop/mcp-tts`. Source: [mcpservers.org](https://mcpservers.org/fr/servers/blacktop/mcp-tts)
- resemble-chatterbox skill: `npx skills add https://github.com/calesthio/generative-media-skills --skill resemble-chatterbox`, local `pip install chatterbox-tts`, or the hosted API with a Bearer key. Source: [skills.sh](https://skills.sh/calesthio/generative-media-skills/resemble-chatterbox)
- ElevenLabs MCP: `uvx elevenlabs-mcp` with `ELEVENLABS_API_KEY` (archived), or the hosted MCP via OAuth. Source: [GitHub](https://github.com/elevenlabs/elevenlabs-mcp)

### Inferences
- In a sandboxed or cloud container with a TLS proxy, edge-tts (aiohttp + certifi) fails certificate verification until the proxy CA is appended to the venv's certifi bundle (verified). Any skill wrapping it will hit the same issue.
- Lowest-friction setup in Claude Code: install `aahl/skills@edge-tts` (or just `pip install edge-tts`) and call it with `--voice ar-TN-HediNeural --write-media vo.mp3 --write-subtitles vo.srt`.

### Gaps
- Exact contents of `aahl/skills/edge-tts/SKILL.md` and `the-qai-lab .../rules/setup.md` were not read in full.

## Q3. Trustworthy and maintained vs abandoned

### Takeaway
The trustworthy, maintained options are the big vendor or framework skills (HyperFrames media-use, the Remotion skill, ElevenLabs skills) and the `edge-tts` library itself. Most dedicated TTS MCP servers are one-person projects with a handful of stars. Several are stale (yuiseki edge-tts MCP) or deprecated (redstoneleo SSE, ElevenLabs' local MCP repo archived), and the Chatterbox engine itself is retired.

### Cited Findings
- `aahl/skills` (166 stars, 9.8K installs on edge-tts) is the most-adopted free TTS skill. Source: [skills.sh](https://skills.sh/aahl/skills/edge-tts)
- `heygen-com/hyperframes` (98.7K stars, media-use 1.8M installs) is maintained, but its free path is Kokoro (no Arabic). Source: [skills.sh](https://skills.sh/heygen-com/hyperframes/media-use)
- `s-n-n/edge-tts-mcp` has only 1 star. Source: [GitHub](https://github.com/s-n-n/edge-tts-mcp)
- yuiseki edge-tts MCP was last pushed April 2025. Source: [awesome.ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fyuiseki%2Fedge_tts_mcp_server) (via search summary)
- ElevenLabs local MCP repo is archived in favor of the hosted MCP. Source: [GitHub](https://github.com/elevenlabs/elevenlabs-mcp)
- Chatterbox is retired as of August 2026. Source: [GitHub](https://github.com/resemble-ai/chatterbox)
- `openclaw sherpa-onnx-tts` failed the Snyk audit on skills.sh. Source: [skills.sh](https://skills.sh/openclaw/openclaw/sherpa-onnx-tts)
- `edge-tts` is actively released (7.4.2 installed today), and its voice list is live from Microsoft's service. Source: local `pip show edge-tts`

### Inferences
- Edge-TTS rides on Microsoft's unofficial Read Aloud endpoint. It is free and needs no key, but it is not an officially licensed or guaranteed API: Microsoft could block it, and commercial-use rights are unclear. Treat it as a risk for monetized videos and keep a local fallback. This is an inference; no Microsoft ToS text was checked.
- Small skill wrappers (tens of installs) are thin SKILL.md files around a CLI. Their own maintenance matters less than the underlying engine's.

### Gaps
- No authoritative source checked on Microsoft's terms for commercial use of Edge Read Aloud voices.
- The ElevenLabs free tier's commercial-use and attribution terms were not verified in this pass.

## Q4. If no good Arabic skill exists, which is easiest to adapt

### Takeaway
No dedicated Arabic TTS skill exists. The easiest adaptation is to take an edge-tts skill (`aahl/skills@edge-tts`, or `the-qai-lab ... edge-tts-remotion` for Remotion) and pin Arabic voices: `ar-TN-*` for Tunisian, `ar-SA-*` or `ar-EG-*` for MSA-style narration. Alternatively, swap the stickman skill's Kokoro call in `scripts/tts.py` for an edge-tts call, keeping its line caching, pauses and loudness pipeline.

### Cited Findings
- Edge-TTS has 32 Arabic voices with SRT timing output, verified working for Tunisian. Source: local test
- The stickman `tts.py` is structured around a `k.create(text, voice, speed, lang)` call per line, with a cache in `voice_parts/`, pause tags, and output of `vo.wav`/`vo.mp3`/`vo_lines.json`. Replacing the engine call is a contained change. Source: local `/root/.claude/skills/stickman/scripts/tts.py`
- `edge-tts-remotion` already targets Remotion with MP3 + SRT. Source: [skills.sh](https://skills.sh/the-qai-lab/qai-video-skills/edge-tts-remotion)
- The Remotion official voiceover rule explicitly allows substituting any TTS that outputs an audio file. Source: local Remotion plugin `voiceover.md`
- For fully offline Arabic, `pip install chatterbox-tts` (Multilingual, `ar`) or Piper `ar_JO-kareem` are the only open-weight engines found. Neither has a meaningful skill wrapper. Sources: [Chatterbox](https://github.com/resemble-ai/chatterbox); [Piper model card](https://huggingface.co/rhasspy/piper-voices/raw/main/ar/ar_JO/kareem/medium/MODEL_CARD)

### Inferences
- Recommended stack: an edge-tts-based skill (online, free, many dialects, best quality among free options), plus a local fallback (Chatterbox Multilingual on GPU, or Piper kareem on CPU) in case the Edge endpoint is blocked.
- Edge's SRT gives cue-level, not word-level, timing. Word-level captions would still need forced alignment or Whisper transcription in Arabic.

### Gaps
- No subjective quality comparison between Edge Arabic voices, Chatterbox Arabic and Piper kareem.
- Whether edge-tts word-boundary metadata (WordBoundary events) is exposed by the existing skills was not checked.
