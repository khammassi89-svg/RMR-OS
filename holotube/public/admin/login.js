const $ = (id) => document.getElementById(id);
fetch('/api/admin/login').then((r) => r.json()).then((r) => { $('code-row').hidden = !r.twoStep; });
$('login').onsubmit = async (e) => {
  e.preventDefault();
  const r = await fetch('/api/admin/login', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ password: $('password').value, code: $('code').value }) }).catch(() => null);
  if (r?.ok) location = '/admin/';
  else $('message').textContent = (await r?.json().catch(() => null))?.error ?? 'The server is not answering. (الخادم لا يجيب)';
};
