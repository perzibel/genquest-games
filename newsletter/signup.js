// The newsletter's sign-up form. It posts to our one server (a Google Apps Script web app), which emails a confirm link and
// then the gift code. While SERVER is empty the page only says that the newsletter opens soon.
const SERVER = '';
const GAMES = {   // ?game=...: a name the server's "codes" sheet knows, and what its welcome code gives
  arcade: 'Confirm your email and we send you a code for 500 Tickets in GenQuest Arcade.',
};
const SAY = {
  ok: 'Check your email and tap CONFIRM. Your gift code comes right after. Nothing there? Look in the spam folder.',
  email: 'This address does not look right.', consent: 'Tick the box first, so we know it is fine to write to you.',
  busy: 'Too many sign-ups today. Please try again tomorrow.', error: 'That did not work. Please try again later.', soon: 'The newsletter opens soon.',
};
const $ = (id) => document.getElementById(id);
const server = SERVER || (location.hostname === 'localhost' ? new URLSearchParams(location.search).get('server') ?? '' : '');   // (localhost: our own checks)
const asked = new URLSearchParams(location.search).get('game'), game = Object.hasOwn(GAMES, asked) ? asked : 'arcade';

if (server) { $('form').hidden = false; $('gift').textContent = GAMES[game]; $('gift').hidden = false; $('says').textContent = ''; } else $('says').textContent = SAY.soon;

$('form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const email = $('email').value.trim().toLowerCase();
  if (!/^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$/.test(email)) { $('says').textContent = SAY.email; $('email').focus(); return; }
  if (!$('consent').checked) { $('says').textContent = SAY.consent; return; }
  $('send').disabled = true; $('says').textContent = 'One moment…';
  let r = null;
  // (plain text on purpose: an Apps Script web app cannot answer the question a browser asks before it sends JSON)
  try { r = await (await fetch(server, { method: 'POST', body: JSON.stringify({ email, game, consent: true }), credentials: 'omit' })).json(); } catch { /* offline, or no answer */ }
  if (r?.ok === true) { $('form').hidden = true; $('gift').hidden = true; $('says').textContent = SAY.ok; return; }
  $('send').disabled = false; $('says').textContent = SAY[r?.why] ?? SAY.error;
});
