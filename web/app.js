// One page for everything: / asks for a username, /<username> plays the report,
// /_card/<username> is the share image that server.py takes a picture of.
import { scene } from '/scenes.js';

const stage = document.getElementById('stage'), bar = document.getElementById('bar');
const card = location.pathname.startsWith('/_card/');
const name = location.pathname.replace(/^\/(_card\/)?/, '');
const fonts = Promise.all(['40px "League Gothic"', '40px Shrikhand'].map(f => document.fonts.load(f)));

// Everything from GitHub goes in as text, never as HTML: a commit message can say anything.
function el(tag, more = {}, ...inside) {
  const e = Object.assign(document.createElement(tag), more);
  e.append(...inside);
  return e;
}
const line = (bits, more) => el('p', more, ...bits.map(([text, fact]) => fact ? el('b', {}, text) : text.replace(/(\d) (am|pm)\b/, '$1\u00a0$2')));
const facts = joke => [...joke.setup, ...joke.punch].filter(b => b[1]).map(b => b[0]);

function set(n, values) {
  const s = scene(n, values);
  document.body.style.setProperty('--bg', s.bg);
  document.body.classList.toggle('dark', !!s.dark);
  return el('div', { className: 'draw', innerHTML: s.svg });
}

// As big as the words can go in the space they have. A word is only broken in half when
// keeping it whole would make everything tiny, as with a long repo name.
function fit(say, snap = false) {
  const inside = say.firstElementChild, css = getComputedStyle(say);
  inside.classList.toggle('snap', snap);
  const high = say.clientHeight - parseFloat(css.paddingTop) - parseFloat(css.paddingBottom);
  let small = 18, big = 130;
  while (big - small > 1) {
    const size = (small + big) / 2;
    inside.style.fontSize = size + 'px';
    inside.offsetHeight <= high && inside.scrollWidth <= inside.clientWidth ? small = size : big = size;
  }
  inside.style.fontSize = small + 'px';
  if (!snap && small < 34) fit(say, true);
}

// The thud under each punchline, made here so there's no sound file.
let audio, loud = true;
function boom() {
  if (!loud) return;
  try {
    audio ??= new AudioContext();
    const t = audio.currentTime, tone = audio.createOscillator(), level = audio.createGain();
    tone.frequency.setValueAtTime(150, t);
    tone.frequency.exponentialRampToValueAtTime(36, t + .5);
    level.gain.setValueAtTime(.9, t);
    level.gain.exponentialRampToValueAtTime(.001, t + 1.3);
    tone.connect(level).connect(audio.destination);
    tone.start(t);
    tone.stop(t + 1.3);
  } catch { /* no sound, still funny */ }
}

function ask(title, lead, n) {
  const input = el('input', { name: 'name', placeholder: 'GitHub username', ariaLabel: 'GitHub username', autocomplete: 'off', autocapitalize: 'off', spellcheck: false, required: true });
  const wrong = el('p', { className: 'small', role: 'alert' });
  const form = el('form', {}, input, el('button', {}, 'Go on, then'));
  form.onsubmit = e => {
    e.preventDefault();
    // People paste @CostaFot and whole profile links too.
    const who = input.value.trim().replace(/^(https?:\/\/)?(www\.)?github\.com\//i, '').replace(/^@/, '').replace(/[/?#].*$/, '');
    if (/^[a-z\d](-?[a-z\d]){0,38}$/i.test(who)) location.href = '/' + who;
    else wrong.textContent = 'GitHub usernames only have letters, numbers and hyphens in them.';
  };
  const drawing = set(n);
  stage.replaceChildren(el('div', { className: 'say' }, el('div', {}, el('h1', {}, title), el('p', { className: 'lead' }, lead), form, wrong,
    el('p', { className: 'small' }, 'Public GitHub data only. Nothing to do with GitHub, who would like that made clear.'))), drawing);
  bar.hidden = true;
  if (matchMedia('(hover: hover)').matches) input.focus();
}

const nice = (...inside) => el('div', { className: 'nice' }, ...Array.from({ length: 26 }, (_, i) => {
  const bit = el('i');
  bit.style.cssText = `left:${(i * 37) % 100}%;background:${['#ffb3d9', '#a9c8ff', '#b6f0cf', '#ffe08a'][i % 4]};animation-delay:-${(i * .47) % 3.4}s`;
  return bit;
}), ...inside);

async function load() {
  const status = el('p', {}, 'Preparing your celebration…');
  stage.replaceChildren(nice(el('div', { className: 'spin' }), status));
  // It takes ten seconds or so, longer with a lot of commits.
  const later = [[3, 'Reading what you did this year…'], [7, 'Oh.'], [10, 'Oh no.'], [15, 'Hang on, we’re getting someone else to look at this.'], [25, 'Now there are two of us looking at it.'], [45, 'Everyone is looking at it.']]
    .map(([s, text]) => setTimeout(() => status.textContent = text, s * 1000));
  try {
    const r = await fetch('/_api/' + name);
    const answer = await r.json();
    if (!r.ok) throw answer.sorry;
    return answer;
  } finally {
    later.forEach(clearTimeout);
  }
}

function play({ user, jokes }) {
  let at = -1, shown = false, timer, paid = 0;
  new Image().src = `/${name}.png`; // drawn while they read
  const back = el('button', { className: 'quiet', onclick: () => go(at - 1) }, 'Back');
  const count = el('span'), next = el('button', { onclick: () => step() }, 'Next');
  const sound = el('button', { className: 'quiet', onclick: () => { loud = !loud; sound.textContent = loud ? 'Sound on' : 'Sound off'; } }, 'Sound on');
  const respect = el('button', { className: 'pay', onclick: () => pay() });
  bar.replaceChildren(back, count, sound, next);

  function hello() {
    bar.hidden = true;
    stage.replaceChildren(nice(el('strong', {}, `Hi ${user} `, el('span', {}, '👋')), el('p', {}, 'Your 2026 on GitHub was amazing. You should be so proud.'), el('button', { onclick: e => { e.stopPropagation(); step(); } }, 'Celebrate with me ✨')));
  }

  function go(i) {
    clearTimeout(timer);
    at = Math.max(-1, Math.min(i, jokes.length));
    shown = false;
    paid = 0;
    if (at < 0) return hello();
    bar.hidden = false;
    next.hidden = at === jokes.length;
    count.textContent = at < jokes.length ? `${at + 1} of ${jokes.length}` : '';
    if (at === jokes.length) return verdict();
    const joke = jokes[at], drawing = set(joke.n, facts(joke));
    drawing.classList.add('arrive');
    const say = el('div', { className: 'say' }, el('div', {}, line(joke.setup), line(joke.punch, { className: 'punch wait' })));
    stage.replaceChildren(say, drawing);
    fit(say);
    // The first one is still the nice wrapped, until its punchline.
    if (at === 0) stage.append(nice(el('strong', {}, joke.setup.map(b => b[0]).join('')), el('p', {}, 'What a year! 🎉')));
    if (joke.n === 27) { respect.textContent = 'Press F'; drawing.append(respect); }
    timer = setTimeout(reveal, joke.punch.length ? at ? 1300 : 2200 : at ? 0 : 1800);
  }

  function reveal() {
    clearTimeout(timer);
    shown = true;
    stage.querySelector('.nice')?.classList.add('gone');
    stage.querySelector('.punch')?.classList.remove('wait');
    const svg = stage.querySelector('.draw svg');
    svg?.classList.add('jolt');
    boom();
  }

  const step = () => at >= 0 && at < jokes.length && !shown ? reveal() : go(at + 1);

  function pay() {
    const graves = Number(facts(jokes[at])[0]);
    if (paid >= graves) return;
    paid++;
    const f = el('div', { className: 'respect', ariaHidden: true }, 'F');
    f.style.left = 5 + Math.random() * 80 + '%';
    f.onanimationend = () => f.remove();
    stage.append(f);
    respect.textContent = paid < graves ? `F (${graves - paid} to go)` : 'They’d have wanted you to finish one';
  }

  function verdict() {
    set('hello');
    const picture = el('img', { src: `/${name}.png`, alt: `${user}, ${[...jokes.at(-1).setup, [' ']].concat(jokes.at(-1).punch).map(b => b[0]).join('')}` });
    const about = el('p', {}, 'Your sentence is that you have to post this.');
    picture.onerror = () => { picture.hidden = true; about.textContent = 'The picture didn’t come out. Reload the page to try again.'; };
    const copy = el('button', { onclick: async () => { try { await navigator.clipboard.writeText(location.href); copy.textContent = 'Copied'; } catch { copy.textContent = location.href; } } }, 'Copy the link');
    stage.replaceChildren(el('div', { className: 'verdict' }, el('h1', {}, ['Guilty', 'Guilty on both counts'][jokes.length - 1] ?? `Guilty on all ${jokes.length} counts`), about, picture,
      el('div', { className: 'row' }, el('a', { className: 'button', href: `/${name}.png`, download: `${user}-2026.png` }, 'Save the image'), copy, el('a', { className: 'button', href: '/' }, 'Do it to someone else'))));
    boom();
  }

  stage.onclick = e => { if (at >= 0 && at < jokes.length && !e.target.closest('a, button')) step(); };
  onkeydown = e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'ArrowRight' || (e.key === ' ' && !e.target.closest('a, button'))) { e.preventDefault(); if (at < jokes.length) step(); }
    if (e.key === 'ArrowLeft') go(at - 1);
    if (e.key.toLowerCase() === 'f' && respect.isConnected) pay();
  };
  onresize = () => { const say = stage.querySelector('.say'); if (say) fit(say); };
  hello();
}

async function drawCard() {
  document.body.classList.add('card');
  const { user, jokes } = await (await fetch('/_api/' + name)).json();
  const joke = jokes.at(-1), drawing = set(joke.n, facts(joke));
  bar.hidden = false;
  bar.replaceChildren(el('span', {}, `${user}’s stupid GitHub wrapped, 2026`), el('span', {}, 'want yours?'));
  const say = el('div', { className: 'say' }, el('div', {}, line([[user + ',', true]]), line(joke.setup), line(joke.punch, { className: 'punch' })));
  stage.replaceChildren(say, drawing);
  await fonts;
  fit(say);
}

if (card) drawCard();
else if (!name) ask('Your year on GitHub, wrapped', 'It is not nice about it.', 'hello');
else {
  document.title = `${name}’s stupid GitHub wrapped, 2026`;
  try {
    const answer = await load();
    await fonts;
    play(answer);
  } catch (sorry) {
    if (sorry === 'nobody') ask(`There’s no ${name}`, 'We looked all over GitHub. Check the spelling, or pick on someone who exists.', 'sorry');
    else ask('GitHub isn’t answering', `So ${name} gets away with it for now. Try again in a few minutes.`, 'sorry');
  }
}
