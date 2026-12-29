import { openHost } from './host.js';
import { openOrb } from './orb.js';
import { watchGuests } from './presence.js';
import { keep, tidy } from './ears/keep.js';
import { openRecorded } from './recorded.js';

window.hostLoaded = true;
const VOICE_RATE = 24000;
const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const key = params.get('key') ?? '', kept = localStorage;
if (!kept.getItem('device')) kept.setItem('device', crypto.randomUUID?.() ?? `d-${Date.now()}-${Math.random().toString(36).slice(2)}`);
// This device's own pass, or the owner's display link.
const myPass = () => kept.getItem('pass') ?? key;
const me = () => ({ authorization: `Bearer ${myPass()}`, 'x-device': kept.getItem('device'), ...(kept.getItem('stopped') && { 'x-stopped': '1' }) });
class Blocked extends Error {}
let until = 0; // when this device's key ends
const stage = $('stage'), video = $('video'), image = $('image');

let config, host, audio, socket;
let recorded = null;         // set when he answers from recordings only
let state = 'idle';          // idle -> talking -> waiting (for this guest to leave) -> idle
let ready = false;           // the AI connection can hear us
let speaking = false;        // the avatar's voice is playing
let turnClosed = false;
let queuedMedia = null, currentMedia = null;
let lastActive = 0, lastSeen = 0, firstSeen = 0, distance = Infinity;
let stayed = false;          // the same guests are still there: no second welcome
let hostBusy = 0, waitingSince = 0, cameraWorks = false, deviceProblem = '';
let micOpen = false, micMutedUntil = 0, problem = '';
let voiceStart = 0, voiceSeconds = 0;
let lastAsking = 0, facing = Infinity;  // when somebody last stood close enough, face to the tube
let hall = 0, hallLevels = [];          // how loud the hall is without the host's own voice
// How much stronger than the hall a voice must be (times), and the weakest voice that counts at all.
const NOISE = { quiet: [1.3, 0], hall: [2, 0.002], loud: [3, 0.004] };

const now = () => performance.now();

// ---------- set up ----------

async function getConfig() {
  if (!myPass()) throw new Blocked(kept.getItem('stopped') ? 'removed' : 'none');
  const r = await fetch('/api/display', { headers: me() });
  if (r.status === 401 || r.status === 403) {
    const { code = 'wrong' } = await r.json().catch(() => ({}));
    if (code === 'removed' || code === 'wrong') kept.removeItem('pass');
    if (code === 'stopped' || code === 'removed') kept.setItem('stopped', '1'); // remembered here too: free hosting forgets its list
    throw new Blocked(code);
  }
  if (!r.ok) throw new Error('The server is not answering.');
  const { licence, seal, ...fresh } = await r.json();
  kept.removeItem('stopped');
  if (licence?.pass) kept.setItem('pass', licence.pass); // the owner gave this device more time
  until = licence?.until ?? 0;
  // Free hosting forgets the switches when it restarts. The tube remembers them and gives them back.
  const mine = JSON.parse(kept.getItem('settings') ?? 'null');
  if (mine?.rev > fresh.rev) {
    const back = await fetch('/api/display/restore', { method: 'POST', headers: { ...me(), 'content-type': 'application/json' }, body: JSON.stringify(mine) }).catch(() => null);
    if (!back) return fresh; // no internet
    kept.removeItem('settings');
    if (back.ok) return getConfig();
  }
  kept.setItem('settings', JSON.stringify({ seal, rev: fresh.rev, display: fresh.display, categories: fresh.answers.categories.map(({ id, on }) => ({ id, on })) }));
  return fresh;
}

// With a copy of the page on the device the tube also starts without internet.
async function keepPage() {
  const sw = navigator.serviceWorker;
  if (!sw) return;
  const first = !sw.controller;
  await sw.register('sw.js');
  if (!first) return;
  await Promise.race([new Promise((r) => { sw.oncontrollerchange = r; if (sw.controller) r(); }), new Promise((r) => setTimeout(r, 5000))]);
  // What was loaded before the copy existed is asked for once more.
  const loaded = performance.getEntriesByType('resource').map((x) => x.name).filter((u) => u.startsWith(location.origin) && !u.includes('/api/'));
  await Promise.all([location.href, ...new Set(loaded)].map((u) => fetch(u)));
}

function layout() {
  const { rotation, background } = config.display;
  const side = rotation % 180 !== 0;
  let w = side ? innerHeight : innerWidth, h = side ? innerWidth : innerHeight;
  if (w > h) w = Math.round((h * 9) / 16); // a normal computer screen: show a tube-shaped preview
  stage.style.cssText = `width:${w}px;height:${h}px;transform:translate(-50%,-50%) rotate(${rotation}deg);--w:${w}px`;
  document.documentElement.style.setProperty('--bg', background);
}

async function openMic() {
  const stream = await navigator.mediaDevices.getUserMedia({
    // Automatic gain would make far voices as strong as near ones.
    audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: !recorded, channelCount: 1 },
  });
  await audio.audioWorklet.addModule('mic-worklet.js');
  stream.getAudioTracks()[0].onended = () => deviceFailed('Microphone: stopped');
  const mic = new AudioWorkletNode(audio, 'mic', { numberOfOutputs: 0 });
  audio.createMediaStreamSource(stream).connect(mic);
  mic.port.onmessage = ({ data }) => {
    const open = guestMaySpeak();
    if (recorded) measureHall(data.level);
    if (micOpen && !open) sendJson({ type: 'micOff' });
    micOpen = open;
    if (open) socket.send(data.pcm);
    const level = open ? Math.min(1, data.level * 12) : 0;
    $('status').style.setProperty('--level', level);
    host.hear(level);
  };
}

// The hall is what the microphone hears most of the time. A guest who stands at the tube is clearly stronger than that.
function measureHall(level) {
  if (speaking || now() < micMutedUntil) return;
  hallLevels.push(level);
  if (hallLevels.length % 25) return; // once a second
  if (hallLevels.length > 500) hallLevels = hallLevels.slice(-500); // the last 20 seconds
  hall = [...hallLevels].sort((a, b) => a - b)[Math.floor(hallLevels.length / 2)];
  const [times, least] = NOISE[config.display.noise];
  recorded.loud = Math.max(least, hall * times);
}

// With recorded answers, a question counts only while somebody stands close with the face to the tube.
// `ago`: how long the recognizer needed; the guest may have looked away since.
const someoneAsks = (ago = 0) => !recorded || !cameraWorks || now() - ago - lastAsking < 2500;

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
  return !speaking && !currentMedia?.playing && now() > micMutedUntil && someoneAsks();
}

// ---------- conversation ----------

const sendJson = (msg) => socket?.readyState === WebSocket.OPEN && socket.send(JSON.stringify(msg));

function startTalking({ welcome = true } = {}) {
  if (state !== 'idle') return;
  state = 'talking';
  ready = false;
  problem = '';
  lastActive = now();
  hideMedia();
  if (welcome) host.greet();
  const ws = (socket = recorded ? recorded.open({ welcome, canHear: (ago) => someoneAsks(ago) })
    : new WebSocket(`${location.origin.replace('http', 'ws')}/live?key=${encodeURIComponent(myPass())}&rate=${audio.sampleRate}`));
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
      if (m.now || !speaking) playQueued({ silent: Boolean(m.now), seconds: m.seconds });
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
  }
  voiceSeconds += buffer.byteLength / 2 / VOICE_RATE;
  host.say(buffer);
}

function closeTurn() {
  if (!speaking || turnClosed) return;
  turnClosed = true;
  host.endOfTurn();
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
  host.stop();
  speaking = false;
  clearCaption();
}

// ---------- the invitation to ask ----------

// The first line is the headline, the others stand under it.
function drawInvite() {
  $('invite').replaceChildren(...config.display.invite.split('\n').map((t) => t.trim()).filter(Boolean).map((text, i) => Object.assign(document.createElement(i ? 'p' : 'h1'), { textContent: text, dir: 'auto', className: /\p{Script=Arabic}/u.test(text) ? '' : 'english' })));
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

function playQueued(how) {
  if (!queuedMedia) return;
  showMedia(queuedMedia, how);
  queuedMedia = null;
}

// `silent`: a film that plays while the host speaks for so many `seconds`. It stays on its last picture until the next answer.
function showMedia(item, { attract = false, silent = false, seconds = 0 } = {}) {
  hideMedia();
  const isVideo = item.kind === 'video';
  currentMedia = { ...item, attract, silent, playing: isVideo && !attract && !silent };
  video.hidden = !isVideo;
  image.hidden = isVideo;
  const shown = currentMedia;
  const fit = (w, h) => { // called once the file is ready, so no empty box covers the host
    if (shown !== currentMedia) return;
    $('media').hidden = false;
    stage.classList.toggle('tall-media', h > w);
    stage.classList.toggle('with-media', h <= w);
    stage.classList.toggle('film', isVideo && silent);
  };
  if (isVideo) {
    video.onloadedmetadata = () => {
      // One film serves both ways of speaking Arabic: a little slower or faster, it ends just after the last word.
      if (silent && seconds) video.playbackRate = Math.min(1.3, Math.max(0.75, video.duration / (seconds + 1.2)));
      fit(video.videoWidth, video.videoHeight);
    };
    video.loop = attract;
    video.muted = attract || silent;
    video.src = mediaUrl(item);
    video.play().catch((e) => { console.error('[video]', e.message); mediaDone(); });
  } else {
    image.onload = () => fit(image.naturalWidth, image.naturalHeight);
    image.src = mediaUrl(item);
  }
}

// With recorded answers, videos and pictures are kept on the device and play from there.
const onDevice = new Map();
const mediaUrl = (item) => onDevice.get(item.file) ?? `/media/${item.file}`;

async function keepMedia() {
  navigator.storage?.persist?.().catch(() => {});
  await tidy([...config.media, ...config.answers.items, ...config.answers.items.flatMap((i) => [i.standard ?? [], i.english ?? []].flat())].map((m) => `/media/${m.file}`));
  for (const m of config.media) {
    try { onDevice.set(m.file, URL.createObjectURL(await (await keep(`/media/${m.file}`)).blob())); } catch (e) { console.warn('[files]', e.message); }
  }
}

function hideMedia() {
  currentMedia = null;
  $('media').hidden = true;
  stage.classList.remove('with-media', 'tall-media', 'film');
  video.pause();
  video.removeAttribute('src');
  video.load();
}

function mediaDone() {
  if (!currentMedia || currentMedia.attract || (currentMedia.silent && !video.error)) return;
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
    if (firstSeen && lastSeen - firstSeen > (recorded ? 1200 : 700)) startTalking({ welcome: !(recorded && stayed) });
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
    stayed = t - lastSeen <= 3000 && !problem;
    firstSeen = 0;
  }
  if (!present && t - lastSeen > 3000) stayed = false;

  $('invite').classList.toggle('on', $('invite').hasChildNodes() && !speaking && !currentMedia && !$('caption').classList.contains('on') && !$('notice').textContent);
  $('invite').classList.toggle('arabic-only', Boolean(recorded) && !recorded.last.english); // he invites in English once he understands it
  $('status').dataset.state = state !== 'talking' || speaking || currentMedia?.playing ? 'idle' : guestMaySpeak() ? 'listening' : 'connecting';
  if (!$('debug').hidden) {
    $('debug').textContent = [
      `state      ${state}${ready ? ' (connected)' : ''}`,
      `guest      ${distance === Infinity ? 'nobody' : distance.toFixed(1) + ' m'}  (starts at ${d.startDistance} m)`,
      ...(recorded ? [`asking     ${someoneAsks() ? 'yes' : 'no'}  (face to the tube ${facing === Infinity ? '-' : facing.toFixed(1) + ' m'}, listens up to ${d.listenDistance} m)`, `hall       ${(hall * 1000).toFixed(1)}  (a guest must reach ${(Math.max(NOISE[d.noise][1], hall * NOISE[d.noise][0]) * 1000).toFixed(1)}, last ${((recorded.last.level ?? 0) * 1000).toFixed(1)})`] : []),
      `microphone ${micOpen ? 'open' : 'closed'}`,
      `voice      ${speaking ? 'speaking' : 'silent'}`,
      ...(recorded ? [`heard      ${recorded.last.text ?? ''}  (${recorded.last.language ?? '-'}${recorded.last.english ? '' : `, English is still loading ${recorded.last.trouble}`})`, `answer     ${recorded.last.answer ?? ''}  (${(recorded.last.score ?? 0).toFixed(2)}, ${recorded.last.ms ?? 0} ms)`] : []),
      `problem    ${deviceProblem || problem || 'none'}`,
      'keys       space = start/stop, D = hide this',
    ].join('\n');
  }
}

function toggle() {
  if (state === 'talking') return stopTalking();
  state = 'idle';
  lastSeen = lastAsking = now();
  startTalking();
}

function toggleDebug() {
  $('debug').hidden = !$('debug').hidden;
  $('camview').hidden = $('debug').hidden;
}

async function main() {
  await keepPage().catch((e) => console.warn('[files]', e.message));
  config = await getConfig();
  const shown = JSON.stringify(config);
  layout();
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
  const { look, background } = config.display, common = { canvas: $('avatar'), audio, sampleRate: VOICE_RATE, onVoiceEnd };
  stage.classList.toggle('orb', look === 'orb');
  host = look === 'orb' ? await openOrb({ ...common, background }) : await openHost({ ...common, url: `/avatars/${config.host.avatar}` });
  stage.classList.toggle('dark', Boolean(host.dark));
  drawInvite();
  if (config.answers.on) {
    recorded = await openRecorded({ answers: config.answers, arabic: config.display.arabic, audio, onLoading: (n, of) => { $('notice').textContent = n < of ? `Loading… ${n}/${of}` : 'Preparing… The first time this takes a few minutes.'; } });
    keepMedia().catch((e) => console.warn('[files]', e.message));
  }
  $('notice').textContent = '';

  await openMic().catch((e) => deviceFailed(`Microphone: ${e.message}`));
  watchGuests({
    cameraRotation: config.display.cameraRotation,
    canvas: $('camview'),
    onLost: () => deviceFailed('Camera: stopped'),
    onSeen(nearest, nearestFacing) {
      distance = nearest;
      facing = nearestFacing;
      if (facing <= config.display.listenDistance * 1.15) lastAsking = now();
      const metres = recorded && state === 'idle' ? nearestFacing : nearest; // who walks past is not greeted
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

  // The admin page shows whether the tube is well. What guests say stays on the tube.
  const report = () => recorded && fetch('/api/display/status', { method: 'POST', headers: { ...me(), 'content-type': 'application/json' }, body: JSON.stringify({
    english: recorded.last.english, trouble: recorded.last.trouble, language: recorded.last.language, answer: recorded.last.answer, ms: recorded.last.ms, problem: deviceProblem || problem,
  }) }).catch(() => {});
  report();
  setInterval(report, 30_000);

  // Pick up changes from the admin page, and new versions, while nobody is there.
  setInterval(async () => {
    if (state !== 'idle') return;
    if (until && until <= Date.now()) return location.reload(); // also without internet
    const fresh = await getConfig().catch((e) => { if (e instanceof Blocked) location.reload(); });
    if (fresh && JSON.stringify(fresh) !== shown && state === 'idle') location.reload();
  }, 20_000);
  window.holotube = { get state() { return { state, ready, speaking, micOpen, media: currentMedia?.id, distance, problem: deviceProblem || problem }; }, get host() { return host; }, get recorded() { return recorded?.last; } };
}

// ---------- the key ----------

const WHY = {
  none: ['أدخل مفتاح التفعيل', 'Enter your activation key'],
  wrong: ['المفتاح غير صحيح', 'This key is not valid'],
  expired: ['انتهت مدة المفتاح', 'This key has expired'],
  full: ['المفتاح مستخدم على جهاز آخر، تحتاج مفتاحًا جديدًا', 'This key is already used on another device. You need a new key'],
  stopped: ['هذا الجهاز موقوف من الإدارة', 'This device was stopped by the administrator'],
  removed: ['تم حذف هذا الجهاز، أدخل مفتاحًا جديدًا', 'This device was removed. Enter a new key'],
  wait: ['محاولات كثيرة، انتظر 15 دقيقة', 'Too many attempts. Wait 15 minutes'],
  later: ['الخادم مشغول، حاول بعد دقيقة', 'The server is busy. Try again in a minute'],
  net: ['لا يوجد اتصال بالإنترنت', 'No internet connection'],
};
function askForKey(code) {
  const why = (c) => { [$('why-ar').textContent, $('why-en').textContent] = WHY[c] ?? WHY.wrong; $('activate').classList.toggle('refused', c !== 'none'); };
  why(code);
  $('notice').textContent = '';
  $('activate').hidden = false;
  document.body.classList.add('asking');
  if (location.hash) $('licence').value = decodeURIComponent(location.hash.slice(1)); // from a shared link
  fetch('/api/contact').then((r) => r.json()).then(({ email }) => {
    if (!email) return;
    const a = $('contact').querySelector('a');
    a.textContent = email; a.href = `mailto:${email}`;
    $('contact').hidden = false;
  }).catch(() => {});
  $('activate').onsubmit = async (e) => {
    e.preventDefault();
    $('go').disabled = true;
    try {
      const r = await fetch('/api/activate', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ key: $('licence').value, name: $('device-name').value, device: kept.getItem('device') }) });
      const b = await r.json().catch(() => ({}));
      if (r.ok) { kept.setItem('pass', b.pass); kept.removeItem('stopped'); history.replaceState(null, '', location.pathname + location.search); return location.reload(); }
      why(b.code);
    } catch { why('net'); }
    $('go').disabled = false;
  };
  // Started again, or given more time, in the admin page: go on by itself.
  if (myPass()) setInterval(() => getConfig().then(() => location.reload(), () => {}), 15_000);
}

main().catch((e) => {
  if (e instanceof Blocked) return askForKey(e.message);
  console.error(e);
  $('notice').textContent = e.message;
  setTimeout(() => location.reload(), 15_000);
});
