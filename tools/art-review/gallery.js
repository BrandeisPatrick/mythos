// The gallery is independent of the player's saves. It never uploads a vote.
const $ = selector => document.querySelector(selector);
const el = (tag, text, className) => {
  const x = document.createElement(tag);
  if (className) x.className = className;
  if (text) x.textContent = text;
  return x;
};
const options = [...document.querySelectorAll('.option')];
const nav = $('#decks'), library = $('#library'), feedback = $('#feedback');
const summary = $('#summary'), large = $('#large');
const choices = {earlier:'Earlier art', approved:'Approved art', redraw:'Redraw'};
const editions = ['earlier', 'approved'];
const prefix = 'mythos.art.v1.';
const keyFor = c => prefix + c.version;
const revision = new URL(import.meta.url).search;
const path = (c, edition) => 'cards/' + c.id + '-' + edition + '.webp' + revision;
const title = s => s[0].toUpperCase() + s.slice(1);
let list, current, decks, zoomed, imported, saved = true;
const picks = new Map();
const entry = c => picks.get(c.id) || {choice:'',note:''};
const reviewed = c => !!entry(c).choice;
const valid = x => x && typeof x.note === 'string' && x.note.length <= 1600 &&
  (x.choice === '' || Object.hasOwn(choices, x.choice));
function read(key) {
  try { return localStorage.getItem(key); } catch { saved = false; return null; }
}
function write(key, value) {
  try { localStorage.setItem(key, value); } catch { saved = false; }
}
function load(c) {
  let stored;
  try { stored = JSON.parse(read(keyFor(c))); } catch { /* Ignore a malformed record. */ }
  if (valid(stored)) picks.set(c.id, stored);
}
let timer, request = 0, loaded = false;
function notify(text) {
  const toast = $('#notice');
  clearTimeout(timer);
  toast.hidden = false;
  toast.textContent = text;
  timer = setTimeout(() => { toast.hidden = true; }, 2600);
}
function save(c, item) {
  picks.set(c.id, item);
  write(keyFor(c), JSON.stringify(item));
}
function change(patch) {
  save(current, {...entry(current), ...patch});
  update();
  if (!saved) notify('Browser storage unavailable. Export your choices before leaving.');
}
function icon(c) {
  const img = el('img');
  img.alt = '';
  img.src = 'emblems/' + c.deck + '.svg' + revision;
  return img;
}
function nextOpen(cardList, from = -1) {
  for (let i = 1; i <= cardList.length; i++) {
    const c = cardList[(from + i) % cardList.length];
    if (!reviewed(c)) return c;
  }
}
function buildNav() {
  for (const [key, cards] of decks) {
    const first = cards[0];
    const button = el('button');
    button.dataset.deck = key;
    const image = key === 'Shared' ? el('span', '✦', 'deckStar') : icon(first);
    button.append(image, el('span', first.group), el('small'));
    button.addEventListener('click', () => {
      if (current.deck === key) browse(key);
      else show(nextOpen(cards) || cards[0]);
    });
    nav.append(button);
    $('#groups').add(new Option(first.group, key));
  }
}
function update() {
  const n = list.filter(reviewed).length;
  $('#count').textContent = n + ' / ' + list.length;
  const p = $('progress');
  p.max = list.length;
  p.value = n;
  const item = entry(current);
  for (const option of options) {
    const button = option.querySelector('.art');
    const key = option.dataset.edition;
    button.setAttribute('aria-pressed', item.choice === key);
    button.setAttribute('aria-label', 'Choose ' + choices[key].toLowerCase() + ' for ' + current.name);
  }
  $('#redo').setAttribute('aria-pressed', item.choice === 'redraw');
  $('#reset').disabled = !item.choice;
  $('#note span').textContent = item.note ? 'Edit note' : 'Add note';
  $('#note').classList.toggle('has-note', !!item.note);
  $('#continue').firstChild.nodeValue = n === list.length ? 'Review complete' : 'Next unreviewed';
  for (const button of nav.children) {
    const cards = decks.get(button.dataset.deck);
    const done = cards.filter(reviewed).length;
    const label = button.querySelector('small');
    label.textContent = done + ' / ' + cards.length;
    label.classList.toggle('done', done === cards.length);
    if (current.deck === button.dataset.deck) button.setAttribute('aria-current','true');
    else button.removeAttribute('aria-current');
  }
}
function enablePair(ready) {
  loaded = ready;
  $('#pair').setAttribute('aria-busy', !ready);
  for (const button of document.querySelectorAll('.option button, #redo, #note')) button.disabled = !ready;
}
async function loadPair(card) {
  const sequence = ++request;
  enablePair(false);
  $('#retry').hidden = true;
  const pending = options.map(option => {
    const image = el('img'), key = option.dataset.edition;
    image.alt = card.name + ' · ' + choices[key];
    image.draggable = false;
    option.querySelector('img').replaceWith(image);
    image.src = path(card, key);
    return image.decode();
  });
  try {
    await Promise.all(pending);
    if (sequence === request) enablePair(true);
  } catch {
    if (sequence !== request) return;
    $('#retry').hidden = false;
    $('#pair').setAttribute('aria-busy','false');
  }
}
function show(card) {
  const changed = current?.deck !== card.deck;
  current = card;
  const cards = decks.get(card.deck);
  $('#family').textContent = card.group;
  $('#type').textContent = title(card.kind);
  $('#grade').textContent = card.rarity;
  $('#title').textContent = card.name;
  const crest = $('#deck-icon');
  crest.hidden = card.deck === 'Shared';
  if (!crest.hidden) crest.src = icon(card).src;
  $('#index').textContent = 'Card ' + (cards.indexOf(card) + 1) + ' of ' + cards.length;
  document.title = card.name + ' · Mythos art gallery';
  loadPair(card);
  update();
  if (changed) nav.querySelector('[aria-current]')?.scrollIntoView({block:'nearest'});
  write(prefix + 'last', card.id);
  if (location.hash.slice(1) !== card.id) history.replaceState(null,'','#' + card.id);
}
function step(delta) {
  show(list[(list.indexOf(current) + list.length + delta) % list.length]);
}
function pick(key) {
  if (!loaded || entry(current).choice === key) return;
  const first = !list.some(reviewed);
  change({choice:key});
  if (first && saved) notify('Saved in this browser. Game art stays the same.');
}
function renderLibrary() {
  const query = $('#find').value.trim().toLowerCase();
  const status = $('#status').value, group = $('#groups').value;
  const rows = list.filter(c => {
    const {choice, note} = entry(c);
    return (!group || group === c.deck) &&
      (!status || (status === 'open' ? !choice : status === 'note' ? !!note : status === choice)) &&
      (c.name + ' ' + c.group + ' ' + c.rarity + ' ' + c.kind).toLowerCase().includes(query);
  });
  const area = $('#results');
  area.replaceChildren();
  $('#browseTitle').textContent = 'Browse cards · ' + rows.length;
  if (!rows.length) area.append(el('p','No matching cards. Try another filter.'));
  for (const c of rows) {
    const tile = el('button', '', 'tile');
    if (c === current) tile.setAttribute('aria-current','true');
    const item = entry(c);
    if (item.choice) tile.dataset.picked = item.choice;
    const art = el('img');
    art.loading = 'lazy';
    art.alt = '';
    art.src = path(c, item.choice === 'earlier' ? 'earlier' : 'approved');
    tile.append(art, el('strong', c.name), el('small', c.group),
      el('em', (choices[item.choice] || 'Unreviewed') + (item.note ? ' · Note' : '')));
    tile.onclick = () => { library.close(); show(c); };
    area.append(tile);
  }
  area.scrollTop = 0;
}
function browse(deck = '', status = '') {
  $('#groups').value = deck;
  $('#status').value = status;
  $('#find').value = '';
  library.showModal();
  renderLibrary();
  $('#results').querySelector('[aria-current]')?.scrollIntoView({block:'nearest'});
}
function editNote() {
  if (!loaded) return;
  $('#forCard').textContent = current.group + ' · ' + current.name;
  $('#words').value = entry(current).note;
  feedback.showModal();
  $('#words').focus();
}
function magnify(key) {
  if (!loaded) return;
  zoomed = key;
  $('#zoomTitle').textContent = current.name + ' · ' + choices[key];
  $('#zoom img').src = path(current, key);
  $('#zoom img').alt = $('#zoomTitle').textContent;
  if (!large.open) {
    $('#zoom').classList.remove('full');
    large.showModal();
  }
}
function tally() {
  $('#storage').textContent = saved
    ? 'Your picks and notes are saved in this browser on this device.'
    : 'Storage is unavailable. Export a copy before closing this tab.';
  const breakdown = $('#breakdown');
  breakdown.replaceChildren();
  for (const [kind, title] of Object.entries({...choices, open:'Unreviewed'})) {
    const n = list.filter(c => (entry(c).choice || 'open') === kind).length;
    const b = el('button');
    b.append(el('span', title), el('b', String(n)));
    b.addEventListener('click', () => { summary.close(); browse('', kind); });
    breakdown.append(b);
  }
}
function records() {
  tally();
  $('#merge').hidden = $('#importStatus').hidden = true;
  summary.showModal();
}
const format = 'mythos-art-review-v1';
function exportChoices(csv = false) {
  const cards = list.map(c => ({id:c.id, deck:c.group, name:c.name, version:c.version, ...entry(c)}));
  let data, type;
  if (csv) {
    const columns = ['deck','name','id','version','choice','note'];
    const quote = value => {
      const s = String(value);
      const safe = /^[\s]*[=+@-]/.test(s) ? "'" + s : s;
      return '"' + safe.replaceAll('"','""') + '"';
    };
    data = '\uFEFF' + [columns.join(','), ...cards.map(c => columns.map(k => quote(c[k])).join(','))].join('\r\n');
    type = 'text/csv';
  } else {
    data = JSON.stringify({format, last:current.id, cards},null,2);
    type = 'application/json';
  }
  const a = el('a');
  a.download = 'Mythos-art-choices.' + (csv ? 'csv' : 'json');
  a.href = URL.createObjectURL(new Blob([data], {type}));
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
function message(text) {
  $('#importStatus').hidden = false;
  $('#importStatus').textContent = text;
}
async function openFile(file) {
  if (!file) return;
  $('#file').value = '';
  $('#merge').hidden = true;
  imported = null;
  try {
    if (file.size > 4000000) throw Error();
    const input = JSON.parse(await file.text());
    if (input?.format !== format || !Array.isArray(input.cards) || input.cards.length > list.length) throw Error();
    const seen = new Set(), rows = [];
    let replacing = 0;
    for (const row of input.cards) {
      const c = list.find(x => x.id === row?.id);
      if (!c || c.version !== row.version || !valid(row) || seen.has(c.id)) throw Error();
      seen.add(c.id);
      if (!row.note && !row.choice) continue;
      const old = entry(c);
      const choice = row.choice || old.choice, note = row.note || old.note;
      if (old.choice === choice && old.note === note) continue;
      if ((old.choice && old.choice !== choice) || (old.note && old.note !== note)) replacing++;
      rows.push([c,{choice,note}]);
    }
    if (!rows.length) return message('There are no new choices or notes to import.');
    imported = {rows, last:input.last};
    message('Update ' + rows.length + ' cards? ' + (replacing
      ? replacing + ' existing reviews will change.' : 'Your other reviews will stay in place.'));
    $('#merge').hidden = false;
  } catch {
    message('Choose an exported Mythos JSON file from this collection. No choices were changed.');
  }
}
function setup() {
  for (const dialog of document.querySelectorAll('dialog')) {
    dialog.querySelector('.exit').onclick = () => dialog.close();
  }
  for (const opt of options) {
    opt.querySelector('.art').onclick = () => pick(opt.dataset.edition);
    opt.querySelector('.enlarge').onclick = () => magnify(opt.dataset.edition);
  }
  $('#switch').onclick = () => magnify(zoomed === 'earlier' ? 'approved' : 'earlier');
  $('#zoom').onclick = () => {
    const full = $('#zoom').classList.toggle('full');
    const pan = $('#pan');
    pan.scrollLeft = full ? (pan.scrollWidth - pan.clientWidth)/2 : 0;
    pan.scrollTop = full ? (pan.scrollHeight - pan.clientHeight)/2 : 0;
  };
  $('#retry').onclick = () => loadPair(current);
  $('#previous').onclick = () => step(-1);
  $('#next').onclick = () => step(1);
  $('#continue').onclick = () => {
    const next = nextOpen(list, list.indexOf(current));
    if (next) show(next);
    else records();
  };
  $('#reset').onclick = () => change({choice:''});
  $('#redo').onclick = () => pick('redraw');
  $('#note').onclick = editNote;
  $('#cancelNote').onclick = () => feedback.close();
  $('#saveNote').onclick = () => {
    feedback.close();
    change({note:$('#words').value.trim()});
  };
  $('#browse').onclick = () => browse();
  $('#index').onclick = () => browse(current.deck);
  $('#find').oninput = $('#groups').onchange = $('#status').onchange = renderLibrary;
  $('#records').onclick = records;
  $('#saveFile').onclick = () => exportChoices();
  $('#csv').onclick = () => exportChoices(true);
  $('#openFile').onclick = () => $('#file').click();
  $('#file').onchange = () => openFile($('#file').files[0]);
  $('#keep').onclick = () => {
    imported = null;
    $('#merge').hidden = $('#importStatus').hidden = true;
  };
  $('#confirm').onclick = () => {
    if (!imported) return;
    const {rows,last} = imported;
    for (const [c, item] of rows) save(c, item);
    imported = null;
    summary.close();
    show(list.find(c => c.id === last) || current);
    notify(saved ? 'Imported ' + rows.length + ' reviews.' : 'Imported to this tab. Export to keep a copy.');
  };
  addEventListener('keydown', e => {
    if ($('dialog[open]') || e.altKey || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const key = e.key.toLowerCase();
    if (key === 'arrowleft') step(-1);
    else if (key === 'arrowright') step(1);
    else if (/^[123]$/.test(key)) pick([...editions,'redraw'][Number(key)-1]);
    else if (key === 'n') editNote();
    else return;
    e.preventDefault();
  });
  addEventListener('hashchange', () => {
    const c = list.find(c => c.id === location.hash.slice(1));
    if (c && !$('dialog[open]')) show(c);
  });
  addEventListener('storage', e => {
    const c = list.find(c => keyFor(c) === e.key);
    if (!c) return;
    picks.delete(c.id);
    load(c);
    update();
    if (summary.open) tally();
    if (library.open) renderLibrary();
  });
}
async function init() {
  const response = await fetch('cards.json' + revision);
  if (!response.ok) throw Error('Card index unavailable');
  list = await response.json();
  if (!list.length || new Set(list.map(c=>c.id)).size !== list.length) throw Error('Invalid card index');
  decks = new Map();
  for (const c of list) {
    if (!decks.has(c.deck)) decks.set(c.deck,[]);
    decks.get(c.deck).push(c);
    load(c);
  }
  buildNav();
  setup();
  const resume = read(prefix + 'last');
  $('#loading').hidden = true;
  $('#studio').hidden = false;
  show(list.find(c => c.id === location.hash.slice(1)) || list.find(c => c.id === resume) || list[0]);
  if (!saved) notify('Export your choices to keep them. Browser storage is unavailable.');
}
init().catch(error => {
  $('#loading').hidden = false;
  $('#loading').textContent = 'Could not open this collection. Reload to try again.';
  console.error(error);
});
