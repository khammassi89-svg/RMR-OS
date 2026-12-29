const $ = (id) => document.getElementById(id);
const FIELDS = ['host.name', 'host.voice', 'host.languages', 'host.greeting', 'host.manner', 'company', 'knowledge', 'answers.on',
  'display.startDistance', 'display.listenDistance', 'display.noise', 'display.arabic', 'display.leaveSeconds', 'display.silentSeconds', 'display.maxMinutes',
  'display.look', 'display.invite', 'display.rotation', 'display.cameraRotation', 'display.background', 'display.captions', 'display.allowInterrupt', 'display.attractMediaId'];
let config, avatars = [], dirty = false;
const history = [];

const say = (text) => { $('message').textContent = text; if (text) scrollTo({ top: 0 }); };
async function api(path, options) {
  const r = await fetch(`/api/admin/${path}`, options);
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.error || `The server answered ${r.status}`);
  return body;
}
const json = (method, body) => ({ method, headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });

function at(path, value) {
  const keys = path.split('.'), last = keys.pop();
  const box = keys.reduce((o, k) => o[k], config);
  return value === undefined ? box[last] : (box[last] = value);
}

function setDirty(v) {
  dirty = v;
  $('save').disabled = !v;
  $('save').textContent = v ? 'Save changes' : 'Saved';
}

function show() {
  drawMedia();
  drawCategories();
  drawArabic();
  for (const f of FIELDS) {
    const el = $(f);
    if (el.type === 'checkbox') el.checked = at(f); else el.value = at(f);
  }
  drawAvatars();
}

function drawAvatars() {
  $('avatars').replaceChildren(...avatars.map((a) => {
    const label = Object.assign(document.createElement('label'), { className: 'avatar' });
    const pick = Object.assign(document.createElement('input'), { type: 'radio', name: 'avatar', checked: a.id === config.host.avatar });
    pick.onchange = () => {
      // Keep whatever staff changed themselves; replace only what still belongs to the previous avatar.
      const before = avatars.find((b) => b.id === config.host.avatar);
      for (const f of ['name', 'voice', 'manner']) {
        const v = config.host[f];
        if (!v && f !== 'manner' || v === before[f]) config.host[f] = a[f];
      }
      config.host.avatar = a.id;
      setDirty(true);
      for (const f of ['host.name', 'host.voice', 'host.manner']) $(f).value = at(f);
    };
    label.append(pick, Object.assign(document.createElement('img'), { src: a.picture, alt: '' }), a.label);
    return label;
  }));
}

// Every category of recorded answers has a switch, and opens to show its questions and answers.
function drawCategories() {
  const { categories, items } = config.answers;
  $('categories-box').hidden = !categories.length;
  $('categories').replaceChildren(...categories.map((c) => {
    const li = document.createElement('li'), label = document.createElement('label'), list = document.createElement('details');
    const mine = items.filter((i) => i.category === c.id);
    label.className = 'check';
    label.dir = 'auto';
    const box = Object.assign(document.createElement('input'), { type: 'checkbox', checked: c.on });
    box.onchange = () => { c.on = box.checked; setDirty(true); };
    label.append(box, c.title);
    list.append(Object.assign(document.createElement('summary'), { textContent: `${mine.length} ${mine.length === 1 ? 'answer' : 'answers'}` }), ...mine.map((i) => {
      const p = Object.assign(document.createElement('p'), { dir: 'auto' });
      p.append(Object.assign(document.createElement('b'), { textContent: i.q[0] ?? i.id }), document.createElement('br'), (config.display.arabic === 'standard' && i.standard?.say) || i.say);
      if (i.english) p.append(document.createElement('br'), Object.assign(document.createElement('span'), { textContent: i.english.say, dir: 'ltr' }));
      return p;
    }));
    li.append(label, list);
    return li;
  }));
}

// Standard Arabic can be chosen as soon as it is recorded. An answer that lacks it is spoken in Qatari.
function drawArabic() {
  const { items } = config.answers, n = items.filter((i) => i.standard).length;
  $('arabic-box').hidden = !items.length;
  $('arabic-standard').disabled = !n;
  $('arabic-note').textContent = n === items.length ? '' : n ? `${n} of ${items.length} answers are recorded in standard Arabic. The others are spoken in Qatari.` : 'Standard Arabic is not recorded yet.';
}

function drawMedia() {
  $('media').replaceChildren(...config.media.map((m) => {
    const li = document.createElement('li');
    const pic = document.createElement(m.kind === 'video' ? 'video' : 'img');
    pic.src = `/media/${m.file}`;
    if (m.kind === 'video') Object.assign(pic, { muted: true, controls: true, preload: 'metadata' });
    const box = document.createElement('div');
    const field = (prop, label) => {
      const i = Object.assign(document.createElement('input'), { value: m[prop], placeholder: label, ariaLabel: label });
      i.oninput = () => { m[prop] = i.value; setDirty(true); if (prop === 'title') drawAttract(); };
      return i;
    };
    box.append(field('title', 'Title'), field('when', 'Show it when the guest asks about…'));
    const del = Object.assign(document.createElement('button'), { type: 'button', textContent: 'Remove' });
    del.onclick = () => { config.media = config.media.filter((x) => x !== m); setDirty(true); drawMedia(); };
    li.append(pic, box, del);
    return li;
  }));
  drawAttract();
}

function drawAttract() {
  const sel = $('display.attractMediaId');
  sel.replaceChildren(new Option('None, show the avatar', ''), ...config.media.filter((m) => m.kind === 'video').map((m) => new Option(m.title, m.id)));
  sel.value = config.display.attractMediaId;
  if (sel.selectedIndex < 0) { sel.value = ''; config.display.attractMediaId = ''; }
}

for (const f of FIELDS) {
  $(f).addEventListener('input', (e) => {
    at(f, e.target.type === 'checkbox' ? e.target.checked : e.target.value);
    setDirty(true);
  });
}
$('display.arabic').addEventListener('change', drawCategories);
$('form').addEventListener('submit', (e) => e.preventDefault());

async function save() {
  try {
    ({ config } = await api('config', json('PUT', config)));
    setDirty(false);
    show();
    say('');
  } catch (e) { say(`Not saved. ${e.message}`); }
}
$('save').onclick = save;

function upload(file, progress) {
  return new Promise((ok, fail) => {
    const x = new XMLHttpRequest();
    x.open('PUT', `/api/admin/media/${encodeURIComponent(file.name)}`);
    x.upload.onprogress = (e) => progress(`Uploading ${Math.round((e.loaded / e.total) * 100)}%`);
    x.onload = () => { let b = {}; try { b = JSON.parse(x.response); } catch {} x.status === 200 ? ok(b) : fail(new Error(b.error || 'Upload failed')); };
    x.onerror = () => fail(new Error('Upload failed. Check the connection.'));
    x.send(file);
  });
}

function onFile(id, stateId, work) {
  $(id).onchange = async (e) => {
    const file = e.target.files[0];
    e.target.value = '';
    if (!file) return;
    const state = (t) => { $(stateId).textContent = t; };
    try { state('Working…'); state((await work(file, state)) || ''); setDirty(true); } catch (err) { state(err.message); }
  };
}
onFile('media-file', 'media-state', async (file, state) => {
  const m = await upload(file, state);
  config.media.push({ ...m, title: file.name.replace(/\.[^.]+$/, ''), when: '' });
  drawMedia();
});
onFile('brochure', 'brochure-state', async (file, state) => {
  state('Reading the brochure…');
  const { text } = await api('brochure', { method: 'POST', headers: { 'content-type': file.type }, body: file });
  if (!text) throw new Error('No text found in this file.');
  config.knowledge = `${config.knowledge}\n\n${text}`.trim();
  $('knowledge').value = config.knowledge;
  return 'Added at the end. Read it through before you save.';
});

function bubble(cls, text) {
  const d = Object.assign(document.createElement('div'), { className: cls, textContent: text, dir: 'auto' });
  $('chat').append(d);
  d.scrollIntoView({ block: 'nearest' });
  return d;
}
$('ask').onsubmit = async (e) => {
  e.preventDefault();
  const text = $('question').value.trim();
  if (!text) return;
  $('question').value = '';
  if (dirty) await save();
  bubble('guest', text);
  history.push({ role: 'guest', text });
  const wait = bubble('note', 'Thinking…');
  try {
    const r = await api('rehearse', json('POST', { history }));
    wait.remove();
    if (r.text) bubble('host', r.text);
    for (const id of r.shows) bubble('note', `Shows: ${config.media.find((m) => m.id === id)?.title ?? id}`);
    history.push({ role: 'host', text: r.text || '(shows a video)' });
  } catch (err) { wait.textContent = err.message; history.pop(); }
};

addEventListener('beforeunload', (e) => dirty && e.preventDefault());
api('config').then((r) => {
  ({ config, avatars } = r);
  $('voices').replaceChildren(...r.voices.map((v) => new Option(v)));
  $('open-display').href = r.displayPath;
  $('no-key').hidden = !r.noKey;
  $('temporary').hidden = !r.temporary;
  show();
}).catch((e) => say(e.message));

// How the tube itself is doing, as it last told the server.
async function showTube() {
  const t = await (await fetch('/api/admin/tube')).json().catch(() => null), ago = t && Math.round((Date.now() - t.at) / 1000);
  document.getElementById('tube').textContent = !t || ago > 120 ? 'Tube: not connected (الجهاز غير متصل)'
    : `Tube: connected (الجهاز متصل). ${t.english ? 'English: ready (الإنجليزي جاهز)' : `English: still loading (الإنجليزي قيد التحميل) ${t.trouble}`}${t.problem ? `. Problem: ${t.problem}` : ''}`;
}
showTube();
setInterval(showTube, 15_000);
