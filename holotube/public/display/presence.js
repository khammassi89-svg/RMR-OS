// Works out from the camera whether a guest is standing in front of the tube.
// Pictures are checked on the tube itself and never leave it.
const FACE_WIDTH_M = 0.15;
const LENS_FACTOR = 2 * Math.tan((78 / 2) * Math.PI / 180); // the tube's 78 degree lens

// Somebody who walks past shows a side of the face: the nose is then no longer between the eyes.
export function facesUs(landmarks) {
  const [right, left, nose] = landmarks ?? [];
  if (!nose) return true;
  const eyes = Math.abs(left.x - right.x);
  return Math.abs(nose.x - (left.x + right.x) / 2) < eyes * 0.55;
}

export async function watchGuests({ cameraRotation, onSeen, onLost, canvas }) {
  const stream = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, height: { ideal: 720 } } });
  stream.getVideoTracks()[0].onended = onLost;
  const video = Object.assign(document.createElement('video'), { srcObject: stream, muted: true, playsInline: true });
  await video.play();

  const detector = new window.FaceDetection({ locateFile: (f) => `/lib/face/${f}` });
  // Order matters: choosing the far-range model after start-up makes the first check crash.
  detector.setOptions({ model: 'full', minDetectionConfidence: 0.5 });
  await detector.initialize();
  const turned = cameraRotation % 180 !== 0;
  const g = canvas.getContext('2d');

  detector.onResults(({ detections }) => {
    // A face covers fewer pixels the farther away it is; the long side of the picture is the lens width.
    const longSide = Math.max(canvas.width, canvas.height);
    const faces = detections.map(({ boundingBox: b, landmarks }) => {
      g.strokeStyle = '#35d07f';
      g.lineWidth = 4;
      g.strokeRect((b.xCenter - b.width / 2) * canvas.width, (b.yCenter - b.height / 2) * canvas.height, b.width * canvas.width, b.height * canvas.height);
      return { metres: FACE_WIDTH_M / (((b.width * canvas.width) / longSide) * LENS_FACTOR), facing: facesUs(landmarks) };
    }).sort((a, b) => a.metres - b.metres);
    onSeen(faces[0]?.metres ?? Infinity, faces.find((f) => f.facing)?.metres ?? Infinity);
  });

  (async function look() {
    if (video.videoWidth) {
      const scale = 640 / Math.max(video.videoWidth, video.videoHeight);
      const w = video.videoWidth * scale, h = video.videoHeight * scale;
      canvas.width = turned ? h : w;
      canvas.height = turned ? w : h;
      g.translate(canvas.width / 2, canvas.height / 2);
      g.rotate((cameraRotation * Math.PI) / 180);
      g.drawImage(video, -w / 2, -h / 2, w, h);
      g.resetTransform();
      try { await detector.send({ image: canvas }); } catch (e) { console.error('[camera]', e); }
    }
    setTimeout(look, 250);
  })();
}
