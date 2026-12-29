const $ = (id) => document.getElementById(id);
const make = (tag, props, ...inside) => { const e = Object.assign(document.createElement(tag), props); e.append(...inside); return e; };
const say = (t) => { $('message').textContent = t; };
const chosen = new Set();
let list = { devices: [], keys: [] }, fresh = ''; // the key made just now

async function api(path, body) {
  const r = await fetch(`/api/admin/${path}`, body && { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  if (r.status === 401) location = '/admin/login.html';
  const b = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(b.error || `The server answered ${r.status}`);
  return b;
}
const day = (t) => new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
const left = (t) => `${day(t)} (${Math.max(0, Math.ceil((t - list.now) / 86_400_000))} days left)`;
function ago(t) {
  const m = Math.round((list.now - t) / 60_000);
  return m < 2 ? 'now' : m < 90 ? `${m} minutes ago` : m < 2880 ? `${Math.round(m / 60)} hours ago` : `${Math.round(m / 1440)} days ago`;
}
function stateOf(d) {
  if (!d.on) return ['off', 'Stopped (موقوف)'];
  if (d.until && d.until <= list.now) return ['off', 'Expired (منتهي)'];
  return list.now - d.seen < 120_000 ? ['good', 'Working now (يعمل الآن)'] : ['away', 'Not connected (غير متصل)'];
}

const message = (k) => `تطبيق حمد: افتح الرابط في كروم، ثم اضغط تفعيل. المفتاح لجهاز واحد وصالح حتى ${day(k.until)}.
Hamad app: open this link in Chrome and press Activate. The key works on one device until ${day(k.until)}.

${location.origin}/display/#${k.text}

${k.text}`;
const copy = (t) => navigator.clipboard.writeText(t).then(() => say('Copied (تم النسخ)'), () => prompt('Copy (انسخ)', t));

function draw() {
  for (const id of chosen) if (!list.devices.some((d) => d.id === id)) chosen.delete(id);
  $('devices').replaceChildren(...list.devices.map((d) => {
    const [mark, word] = stateOf(d), name = d.name || `Device ${d.id.slice(0, 6)}`, s = d.status;
    const box = make('input', { type: 'checkbox', checked: chosen.has(d.id), ariaLabel: name });
    box.onchange = () => { if (box.checked) chosen.add(d.id); else chosen.delete(d.id); buttons(); };
    const rename = make('button', { type: 'button', textContent: 'Rename (تسمية)' });
    rename.onclick = () => { const n = prompt('Name of this device (اسم الجهاز)', d.name); if (n !== null) act('rename', [d.id], { name: n }); };
    return make('li', {}, make('label', { className: 'check' }, box, make('span', { dir: 'auto', textContent: name })), make('b', { className: mark, textContent: word }),
      make('span', { className: 'about', textContent: [
        `Last seen: ${ago(d.seen)}`, d.until ? `Key: ${d.keyName || d.key}, until ${left(d.until)}` : 'Your own display link, no end date',
        s && (s.english ? 'English: ready' : `English: loading ${s.trouble}`), s?.problem && `Problem: ${s.problem}`].filter(Boolean).join('. ') }), rename);
  }));
  if (!list.devices.length) $('devices').append(make('li', { textContent: 'No device has connected yet. (لا توجد أجهزة بعد)' }));
  $('keys').replaceChildren(...list.keys.map((k) => {
    const over = k.until <= list.now, off = over || !k.on, button = (textContent, onclick) => make('button', { type: 'button', textContent, onclick });
    const actions = make('span', { className: 'actions' });
    if (!off && !k.device) actions.append(
      make('a', { className: 'button', target: '_blank', rel: 'noopener', textContent: 'WhatsApp (واتساب)', href: `https://wa.me/?text=${encodeURIComponent(message(k))}` }),
      button('Copy message (نسخ الرسالة)', () => copy(message(k))));
    actions.append(button('Copy key (نسخ المفتاح)', () => copy(k.text)), button(k.on ? 'Stop (إيقاف)' : 'Start (تشغيل)', () => run(async () => { list = { ...list, ...await api(`keys/${k.id}`, { action: k.on ? 'stop' : 'start' }) }; })));
    return make('li', { className: k.id === fresh ? 'fresh' : '' }, make('span', { dir: 'auto', textContent: k.name || 'No name' }),
      make('b', { className: off ? 'off' : k.device ? 'away' : 'good', textContent: over ? 'Expired (منتهي)' : !k.on ? 'Stopped (موقوف)' : k.device ? 'In use (مستخدم)' : 'Ready to share (جاهز للمشاركة)' }),
      make('span', { className: 'about' }, make('code', { textContent: k.text }), `${k.device ? `Used by: ${k.device}. ` : ''}Until ${left(k.until)}`), actions);
  }));
  buttons();
}
function buttons() {
  for (const b of document.querySelectorAll('[data-do]')) b.disabled = !chosen.size;
  $('all').checked = list.devices.length > 0 && chosen.size === list.devices.length;
}
async function run(what) { try { await what(); say(''); draw(); } catch (e) { say(e.message); } }
const act = (action, ids, more) => run(async () => { list = { ...list, ...await api('devices', { action, ids, ...more }) }; });

$('all').onchange = () => { chosen.clear(); if ($('all').checked) list.devices.forEach((d) => chosen.add(d.id)); draw(); };
for (const b of document.querySelectorAll('[data-do]')) b.onclick = () => {
  if (b.dataset.do === 'delete' && !confirm(`Delete ${chosen.size} device(s)? The app closes on them. (حذف الأجهزة المختارة؟)`)) return;
  act(b.dataset.do, [...chosen], { days: 30 });
};
$('new-key').onsubmit = (e) => {
  e.preventDefault();
  run(async () => {
    fresh = (await api('keys', { name: $('key-name').value, days: $('key-days').value })).id;
    $('key-name').value = '';
    list = await api('devices');
  });
};
$('try').onsubmit = (e) => { e.preventDefault(); run(async () => { $('try-result').textContent = (await api('try-code', { code: $('try-code').value })).fits ? 'It fits (صحيح)' : 'Wrong code (غير صحيح)'; }); };

const load = () => run(async () => {
  list = await api('devices');
  $('two-on').hidden = !list.twoStep; $('two-off').hidden = list.twoStep; $('temporary').hidden = !list.temporary;
  $('phone-key').textContent = list.phoneKey?.match(/.{1,4}/g).join(' ') ?? '';
});
load();
setInterval(() => document.hidden || load(), 15_000);
