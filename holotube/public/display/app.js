import { TalkingHead } from 'talkinghead';
import { HeadAudio } from 'headaudio';
import { watchGuests } from './presence.js';

window.hostLoaded = true;
const VOICE_RATE = 24000;
const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const key = params.get('key') ?? '';
const stage = $('stage'), video = $('video'), image = $('image');

let config, head, audio, socket;
let state = 'idle';          // idle -> talking -> waiting (for this guest to leave) -> idle
let ready = false;           // the AI connection can hear us
let speaking = false;        // the avatar's voice is playing
let turnClosed = false;
let queuedMedia = null, currentMedia = null;
let lastActive = 0, lastSeen = 0, firstSeen = 0, distance = Infinity;
let hostBusy = 0, waitingSince = 0, cameraWorks = false, deviceProblem = '';
let micOpen = false, micMutedUntil = 0, problem = '';
let voiceStart = 0, voiceSeconds = 0;

const now = () => performance.now();

// ---------- set up ----------

async function getConfig() {
  const r = await fetch(`/api/display?key=${encodeURIComponent(key)}`);
  if (r.status === 401) throw new Error('This display link is not valid. Copy it again from the admin page.');
  if (!r.ok) throw new Error('The server is not answering.');
  return r.json();
}

function layout() {
  const { rotation, background } = config.display;
  const side = rotation % 180 !== 0;
  let w = side ? innerHeight : innerWidth, h = side ? innerWidth : innerHeight;
  if (w > h) w = Math.round((h * 9) / 16); // a normal computer screen: show a tube-shaped preview
  stage.style.cssText = `width:${w}px;height:${h}px;transform:translate(-50%,-50%) rotate(${rotation}deg);--w:${w}px`;
  document.documentElement.style.setProperty('--bg', background);
  return h;
}

async function loadAvatar(stageHeight) {
  head = new TalkingHead($('avatar'), {
    audioCtx: audio,
    lipsyncModules: ['en'],
    lipsyncLang: 'en',
    cameraView: 'full',
    cameraDistance: -1.0, // fill the height of the tube
    cameraY: 0.045,
    cameraRotateEnable: false,
    // 1920 lines is sharp at life size and keeps the tube's graphics chip smooth.
    modelPixelRatio: Math.min(1, 1920 / (stageHeight * devicePixelRatio)),
    lightAmbientIntensity: 0.6,
    lightDirectColor: 0xffffff,
    lightDirectIntensity: 11,
    lightDirectPhi: 0.9,
    lightDirectTheta: 1.1,
    avatarIdleEyeContact: 0.5,
    avatarSpeakingEyeContact: 0.8,
  });
  await head.showAvatar({
    url: config.host.avatarUrl,
    body: config.host.avatarBody,
    avatarMood: 'happy',
    baseline: { headRotateX: -0.01, eyeBlinkLeft: 0.05, eyeBlinkRight: 0.05 },
  });

  await head.streamStart({ sampleRate: VOICE_RATE }, null, onVoiceEnd);

  // Lips follow the sound itself, so every language works.
  await audio.audioWorklet.addModule('/lib/headaudio/headworklet.min.mjs');
  const lips = new HeadAudio(audio, { parameterData: { vadGateActiveDb: -40, vadGateInactiveDb: -60 } });
  await lips.loadModel('/lib/headaudio/model-en-mixed.bin');
  head.audioStreamGainNode.connect(lips);
  const delay = new DelayNode(audio, { delayTime: 0.1 }); // time the lip detection needs
  head.audioStreamGainNode.disconnect(head.audioReverbNode);
  head.audioStreamGainNode.connect(delay).connect(head.audioReverbNode);
  lips.onvalue = (name, value) => {
    if (head.mtAvatar[name]) Object.assign(head.mtAvatar[name], { newvalue: value, needsUpdate: true });
  };
  head.opt.update = lips.update.bind(lips);
}

async function openMic() {
  const stream = await navigator.mediaDevices.getUserMedia({
    audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
  });
  await audio.audioWorklet.addModule('mic-worklet.js');
  stream.getAudioTracks()[0].onended = () => deviceFailed('Microphone: stopped');
  const mic = new AudioWorkletNode(audio, 'mic', { numberOfOutputs: 0 });
  audio.createMediaStreamSource(stream).connect(mic);
  mic.port.onmessage = ({ data }) => {
    const open = guestMaySpeak();
    if (micOpen && !open) sendJson({ type: 'micOff' });
    micOpen = open;
    if (open) socket.send(data.pcm);
    $('status').style.setProperty('--level', open ? Math.min(1, data.level * 12) : 0);
  };
}

// A camera or microphone that is not ready at power-on, or is lost later, is tried again by reloading.
function deviceFailed(text) {
  if (deviceProblem) return;
  deviceProblem = text;
  setInterval(() => state !== 'talking' && location.reload(), 30_000);
}

// Unless interruptions are allowed, the microphone closes while the avatar or a video is
// audible. In a loud hall this stops the avatar from hearing and answering itself.
function guestMaySpeak() {
  if (state !== 'talking' || !ready || socket?.readyState !== WebSocket.OPEN) return false;
  if (config.display.allowInterrupt) return true;
  return !speaking && !currentMedia?.playing && now() > micMutedUntil;
}

// ---------- conversation ----------

const sendJson = (msg) => socket?.readyState === WebSocket.OPEN && socket.send(JSON.stringify(msg));

function startTalking() {
  if (state !== 'idle') return;
  state = 'talking';
  ready = false;
  problem = '';
  lastActive = now();
  hideMedia();
  head.makeEyeContact(8000);
  head.playGesture('handup', 2, true);
  const ws = (socket = new WebSocket(`${location.origin.replace('http', 'ws')}/live?key=${encodeURIComponent(key)}&rate=${audio.sampleRate}`));
  ws.binaryType = 'arraybuffer';
  ws.onmessage = ({ data }) => {
    if (ws !== socket) return;
    if (data instanceof ArrayBuffer) return onVoice(data);
    onEvent(JSON.parse(data));
  };
  ws.onclose = () => ws === socket && stopTalking(ready ? '' : 'No connection to the AI service');
}

function stopTalking(reason = '') {
  if (state !== 'talking') return;
  state = 'waiting';
  waitingSince = now();
  problem = reason;
  ready = micOpen = false;
  const ws = socket;
  socket = null;
  ws?.close();
  silence();
  queuedMedia = null;
  hideMedia();
}

function onEvent(m) {
  switch (m.type) {
    case 'ready': ready = true; closeTurn(); break;
    case 'caption': caption(m.text); break;
    case 'heard': lastActive = now(); break;
    case 'turnEnd': closeTurn(); break;
    case 'interrupted': silence(); break;
    case 'showMedia':
      queuedMedia = config.media.find((x) => x.id === m.id);
      if (!speaking) playQueued();
      break;
    case 'hideMedia': queuedMedia = null; hideMedia(); break;
    case 'end': stopTalking(m.reason === 'unavailable' ? 'The AI service is not answering' : ''); break;
  }
}

function onVoice(buffer) {
  if (!speaking) {
    speaking = true;
    turnClosed = false;
    voiceStart = now();
    voiceSeconds = 0;
    head.makeEyeContact(6000);
  }
  voiceSeconds += buffer.byteLength / 2 / VOICE_RATE;
  head.streamAudio({ audio: buffer });
}

function closeTurn() {
  if (!speaking || turnClosed) return;
  turnClosed = true;
  head.streamNotifyEnd();
}

function onVoiceEnd() {
  if (!speaking) return;
  speaking = false;
  lastActive = now();
  micMutedUntil = now() + 350; // let the room echo die down
  setTimeout(() => !speaking && clearCaption(), 1500);
  playQueued();
}

function silence() {
  if (speaking) head.streamInterrupt();
  speaking = false;
  clearCaption();
}

// ---------- captions ----------

let captionQueue = [], captionText = '', captionVoice = -1;

function clearCaption() {
  captionQueue = [];
  captionText = '';
  captionVoice = -1;
  $('caption').classList.remove('on');
}

// Text arrives faster than the voice plays, so each piece waits for its moment.
function caption(text) {
  if (!config.display.captions) return;
  if (speaking && captionVoice !== voiceStart) { clearCaption(); captionVoice = voiceStart; }
  captionQueue.push({ text, at: speaking ? voiceStart + voiceSeconds * 1000 - 900 : 0 });
}

function showCaptions(t) {
  let changed = false;
  while (captionQueue.length && captionQueue[0].at <= t) { captionText += captionQueue.shift().text; changed = true; }
  if (!changed) return;
  const sentences = captionText.trim().match(/[^.!?؟。]+[.!?؟。]*/g) ?? [];
  $('caption').textContent = sentences.slice(-2).join('').trim().slice(-180);
  $('caption').classList.add('on');
}

// ---------- videos and pictures ----------

function playQueued() {
  if (!queuedMedia) return;
  showMedia(queuedMedia);
  queuedMedia = null;
}

function showMedia(item, { attract = false } = {}) {
  hideMedia();
  const isVideo = item.kind === 'video';
  currentMedia = { ...item, attract, playing: isVideo && !attract };
  video.hidden = !isVideo;
  image.hidden = isVideo;
  const shown = currentMedia;
  const fit = (w, h) => { // called once the file is ready, so no empty box covers the host
    if (shown !== currentMedia) return;
    $('media').hidden = false;
    stage.classList.toggle('tall-media', h > w);
    stage.classList.toggle('with-media', h <= w);
  };
  if (isVideo) {
    video.onloadedmetadata = () => fit(video.videoWidth, video.videoHeight);
    video.loop = video.muted = attract;
    video.src = `/media/${item.file}`;
    video.play().catch((e) => { console.error('[video]', e.message); mediaDone(); });
  } else {
    image.onload = () => fit(image.naturalWidth, image.naturalHeight);
    image.src = `/media/${item.file}`;
  }
}

function hideMedia() {
  currentMedia = null;
  $('media').hidden = true;
  stage.classList.remove('with-media', 'tall-media');
  video.pause();
  video.removeAttribute('src');
  video.load();
}

function mediaDone() {
  if (!currentMedia || currentMedia.attract) return;
  hideMedia();
  lastActive = now();
  sendJson({ type: 'mediaEnded' });
}
video.onended = mediaDone;
video.onerror = () => video.hasAttribute('src') && mediaDone();

// ---------- the clock that decides what happens next ----------

function tick() {
  const t = now(), d = config.display;
  const present = t - lastSeen < 1500;
  if (!present) firstSeen = 0;

  showCaptions(t);
  if (state === 'idle') {
    if (firstSeen && lastSeen - firstSeen > 700) startTalking();
    else if (d.attractMediaId && !currentMedia) {
      showMedia(config.media.find((m) => m.id === d.attractMediaId), { attract: true });
    }
  } else if (state === 'talking') {
    const busy = speaking || currentMedia?.playing;
    if (busy) lastActive = t;
    // Voices in the hall must not keep a conversation open: only the camera and the host's own answers count,
    // and answers stop counting when nobody has been seen for half a minute.
    if (currentMedia?.playing || (speaking && t - lastSeen < 30_000)) hostBusy = t;
    const quiet = (t - lastActive) / 1000, away = cameraWorks ? (t - Math.max(lastSeen, hostBusy)) / 1000 : 0;
    if (!busy && (away > d.leaveSeconds || quiet > d.silentSeconds)) stopTalking();
  } else if (t - lastSeen > 3000 || t - waitingSince > (problem ? 15_000 : 60_000)) {
    // Normally wait until this guest has gone. In a crowd, or after a fault, start again anyway.
    state = 'idle';
    firstSeen = 0;
  }

  $('status').dataset.state = state !== 'talking' || speaking || currentMedia?.playing ? 'idle' : guestMaySpeak() ? 'listening' : 'connecting';
  if (!$('debug').hidden) {
    $('debug').textContent = [
      `state      ${state}${ready ? ' (connected)' : ''}`,
      `guest      ${distance === Infinity ? 'nobody' : distance.toFixed(1) + ' m'}  (starts at ${d.startDistance} m)`,
      `microphone ${micOpen ? 'open' : 'closed'}`,
      `voice      ${speaking ? 'speaking' : 'silent'}`,
      `problem    ${deviceProblem || problem || 'none'}`,
      'keys       space = start/stop, D = hide this',
    ].join('\n');
  }
}

function toggle() {
  if (state === 'talking') return stopTalking();
  state = 'idle';
  lastSeen = now();
  startTalking();
}

function toggleDebug() {
  $('debug').hidden = !$('debug').hidden;
  $('camview').hidden = $('debug').hidden;
}

async function main() {
  config = await getConfig();
  const height = layout();
  addEventListener('resize', layout);
  audio = new AudioContext({ sampleRate: VOICE_RATE, latencyHint: 'interactive' });
  if (audio.state !== 'running') {
    // Only in a normal browser. The Android app is allowed to play sound straight away.
    await Promise.race([audio.resume(), new Promise((r) => setTimeout(r, 800))]);
    if (audio.state !== 'running') {
      $('notice').textContent = 'Tap the screen to start';
      await new Promise((r) => { onpointerdown = onkeydown = r; });
      onpointerdown = onkeydown = null;
      await audio.resume();
    }
  }
  $('notice').textContent = 'Loading…';
  await loadAvatar(height);
  $('notice').textContent = '';

  await openMic().catch((e) => deviceFailed(`Microphone: ${e.message}`));
  watchGuests({
    cameraRotation: config.display.cameraRotation,
    canvas: $('camview'),
    onLost: () => deviceFailed('Camera: stopped'),
    onSeen(metres) {
      distance = metres;
      // Once a conversation runs, let the guest step back a little without ending it.
      const reach = config.display.startDistance * (state === 'idle' ? 1 : 1.4);
      if (metres <= reach) { lastSeen = now(); firstSeen ||= lastSeen; }
    },
  }).then(() => { cameraWorks = true; }, (e) => deviceFailed(`Camera: ${e.message}`));

  addEventListener('keydown', (e) => {
    if (e.code === 'Space') toggle();
    if (e.code === 'KeyD') toggleDebug();
  });
  stage.addEventListener('click', toggle);
  if (params.has('debug')) toggleDebug();
  navigator.wakeLock?.request('screen').catch(() => {});
  setInterval(tick, 100);

  // Pick up changes from the admin page while nobody is there.
  setInterval(async () => {
    if (state !== 'idle') return;
    const fresh = await getConfig().catch(() => null);
    if (fresh && fresh.rev !== config.rev && state === 'idle') location.reload();
  }, 20_000);
  window.holotube = { get state() { return { state, ready, speaking, micOpen, media: currentMedia?.id, distance, problem: deviceProblem || problem }; }, get head() { return head; } };
}

main().catch((e) => {
  console.error(e);
  $('notice').textContent = e.message;
  setTimeout(() => location.reload(), 15_000);
});
