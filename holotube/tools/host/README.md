# Making a host

These are the scripts that made the Qatari host. They were written for him (white clothes, black agal) and need small changes for
another person. Python packages: `opencv-python numpy scipy mediapipe onnxruntime`, plus `ffmpeg`.

Work in an empty folder that holds copies of these scripts, `face_landmarker.task` (MediaPipe) and `rvm.onnx`
([RobustVideoMatting](https://github.com/PeterL1n/RobustVideoMatting) `rvm_mobilenetv3_fp32.onnx`).

1. `first.jpg`: a full-length 9:16 picture of an invented person on plain white, hands at rest, mouth closed. Never a real person
   without written permission.
2. `python video.py idle 10 1080p "..."`, then `greet`, `talkA`, `talkB`, `talkC` and `talk1` (10 s of lively talking, only for mouth shapes).
3. For every clip: `python track.py NAME`. For every clip except `talk1`: `python matte.py NAME`.
4. For every clip: `python build.py ends NAME`, then `python build.py clip NAME` (at most three at a time, they need memory).
5. `python build.py mouths`, delete `out/talk1.mp4`, copy `out/*` and a `picture.webp` to `public/avatars/ID` and add the entry in `lib/config.js`.
