#!/usr/bin/env bash
# Siyar film agent: OpenMontage beside the RMR-OS checkout (./OpenMontage), as the skill scripts expect.
set -e
OM_COMMIT=816c0f8aa4ab23ca1b0363282592a6441a1efd28   # pinned: newer OpenMontage breaks Gemini TTS
if [ ! -d OpenMontage/.git ]; then
  git init -q OpenMontage && git -C OpenMontage remote add origin https://github.com/OpenMontageInc/OpenMontage.git
  git -C OpenMontage fetch -q --depth 1 origin "$OM_COMMIT" && git -C OpenMontage checkout -q FETCH_HEAD
fi
cd OpenMontage
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt faster-whisper opencv-python-headless hijridate soundfile "av>=14,<16"   # av 19 breaks faster-whisper (metadata_errors)
.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-small')"
mkdir -p projects
