// node --test tests/js/path_context.test.mjs  (plain node:test, no dependencies)
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
import { createHash, webcrypto } from 'node:crypto';
import { fakeDocument, settle } from './fake_dom.mjs';

const require = createRequire(import.meta.url);
const core = require('../../src/metaphysica/website/js/pm-path-context.js');

const sha = async (buf) => createHash('sha256').update(Buffer.from(buf)).digest('hex');
const dec = (b) => Buffer.from(b).toString('utf8');

test('applyPatch: add, remove and replace', () => {
  const doc = { a: { b: 1, list: [1, 2, 3] }, keep: true };
  const out = core.applyPatch(doc, [
    { op: 'replace', path: '/a/b', value: 9 },
    { op: 'add', path: '/a/list/1', value: 7 },
    { op: 'add', path: '/a/list/-', value: 4 },
    { op: 'add', path: '/a/new', value: 'x' },
    { op: 'remove', path: '/keep' },
  ]);
  assert.deepEqual(out, { a: { b: 9, list: [1, 7, 2, 3, 4], new: 'x' } });
  assert.equal(doc.a.b, 1, 'input is not mutated');
});

test('applyPatch: pointer unescape (~1 then ~0)', () => {
  assert.equal(core.unescapePointer('a~1b~0c'), 'a/b~c');
  assert.equal(core.unescapePointer('~01'), '~1');
  const out = core.applyPatch({ 'a/b': { '~x': 1 } }, [{ op: 'replace', path: '/a~1b/~0x', value: 2 }]);
  assert.deepEqual(out, { 'a/b': { '~x': 2 } });
});

test('applyPatch: bad ops throw', () => {
  assert.throws(() => core.applyPatch({ a: 1 }, [{ op: 'replace', path: '/zzz', value: 1 }]));
  assert.throws(() => core.applyPatch({ a: 1 }, [{ op: 'move', path: '/a', from: '/b' }]));
  assert.throws(() => core.applyPatch({ l: [1] }, [{ op: 'remove', path: '/l/5' }]));
});

test('selection precedence: query, then storage, then main; unknown -> main', () => {
  const known = ['main', 'f--o', 'g--p'];
  assert.equal(core.chooseId('?path=f--o', 'g--p', known), 'f--o');
  assert.equal(core.chooseId('', 'g--p', known), 'g--p');
  assert.equal(core.chooseId('', null, known), 'main');
  assert.equal(core.chooseId('?path=nope--x', 'g--p', known), 'g--p');
  assert.equal(core.chooseId('?path=Bad Id', null, known), 'main');
  assert.equal(core.chooseId('?path=main', 'g--p', known), 'main');
});

test('selection: engine option ids may contain capitals', () => {
  const known = ['main', 'n_gen_source--b3_over_dim_O'];
  assert.equal(core.chooseId('?path=n_gen_source--b3_over_dim_O', null, known),
    'n_gen_source--b3_over_dim_O');
});

test('overlay: matching sha applies the patch', async () => {
  const bytes = Buffer.from(JSON.stringify({ v: 1 }));
  const entry = { base_sha256: await sha(bytes), ops: [{ op: 'replace', path: '/v', value: 2 }] };
  const res = await core.resolveOverlay(bytes, entry, sha, dec);
  assert.equal(res.ok, true);
  assert.deepEqual(JSON.parse(res.text), { v: 2 });
});

test('overlay: sha mismatch is refused', async () => {
  const bytes = Buffer.from(JSON.stringify({ v: 1 }));
  const entry = { base_sha256: '0'.repeat(64), ops: [{ op: 'replace', path: '/v', value: 2 }] };
  const res = await core.resolveOverlay(bytes, entry, sha, dec);
  assert.equal(res.ok, false);
});

test('overlay: no crypto.subtle (sha unavailable) counts as a mismatch', async () => {
  const bytes = Buffer.from('{"v":1}');
  const res = await core.resolveOverlay(bytes, { base_sha256: 'abc', ops: [] }, async () => null, dec);
  assert.equal(res.ok, false);
});

test('overlay: a failing op falls back instead of throwing', async () => {
  const bytes = Buffer.from('{"v":1}');
  const entry = { base_sha256: await sha(bytes), ops: [{ op: 'replace', path: '/gone', value: 1 }] };
  const res = await core.resolveOverlay(bytes, entry, sha, dec);
  assert.equal(res.ok, false);
});

// ---------- T3: the fetch overlay, run as a page runs it ----------

// Browser globals just deep enough to run the classic script in node:vm.
const SITE = 'https://example.test/site/';
const shaOf = (text) => createHash('sha256').update(text).digest('hex');

function element(tagName, attrs = {}) {
  const classes = new Set();
  return {
    tagName, attrs, textContent: '', innerHTML: '', style: {},
    getAttribute: (n) => (n in attrs ? attrs[n] : null),
    setAttribute: (n, v) => { attrs[n] = String(v); },
    removeAttribute: (n) => { delete attrs[n]; },
    hasAttribute: (n) => n in attrs,
    classList: {
      add: (...c) => c.forEach((x) => classes.add(x)),
      remove: (...c) => c.forEach((x) => classes.delete(x)),
      contains: (c) => classes.has(c),
    },
  };
}

function storage() {
  const map = new Map();
  return {
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => map.set(k, String(v)),
    removeItem: (k) => map.delete(k),
    keys: () => [...map.keys()],
  };
}

/** fetch over {path under the site: body text}; logs every requested path. */
function server(files, log = []) {
  return async (input) => {
    const url = new URL(typeof input === 'string' ? input : input.url, SITE + 'Pages/p.html');
    const key = url.pathname.replace('/site/', '');
    log.push(key);
    return key in files ? new Response(files[key], { status: 200 }) : new Response('', { status: 404 });
  };
}

function run(script, sandbox) {
  const file = new URL('../../src/metaphysica/website/js/' + script, import.meta.url);
  const context = vm.createContext({
    URL, URLSearchParams, Response, TextDecoder, Uint8Array, setTimeout, clearTimeout,
    crypto: webcrypto, console: { log() {}, warn() {}, error() {} }, ...sandbox,
  });
  vm.runInContext(readFileSync(file, 'utf8'), context);
  return context;
}

const ID = 'f--o';
const MAIN_PARAMS = '{"v":"MAIN"}';
const patchFor = (extra) => ({ schema: 'metaphysica.path_patch/2', path: ID, files: {}, ...extra });

/** A page on ?path=f--o of a fake site holding one main file. */
function pathPage({ patch, index = {}, query = '?path=' + ID, extra = {}, images = [], dom = null, stored = null }) {
  const files = {
    'AutoGenerated/parameters.json': MAIN_PARAMS,
    'AutoGenerated/path_graph.json': '{"graph":1}',
    ['AutoGenerated/paths/' + ID + '/patch.json']: JSON.stringify(patch ?? null),
    ...extra,
  };
  if (index) files['AutoGenerated/paths/index.json'] = JSON.stringify({ paths: [{ id: ID }], ...index });
  const observers = [];
  const root = { tagName: 'HTML', querySelectorAll: () => images };
  const visits = [];
  const location = {
    href: SITE + 'Pages/p.html' + query, search: query, origin: 'https://example.test',
    assign: (url) => visits.push(url),
  };
  class MutationObserver {
    constructor(fn) { this.fn = fn; observers.push(this); }
    observe() {}
    disconnect() {}
  }
  const currentScript = { src: SITE + 'js/pm-path-context.js' };
  const document = dom ? Object.assign(dom, { currentScript }) : {
    currentScript, documentElement: root,
    readyState: 'loading', addEventListener() {}, querySelector: () => null,
  };
  const onWindow = {};
  const window = {
    fetch: server(files), MutationObserver, crypto: webcrypto,
    addEventListener: (type, fn) => { onWindow[type] = fn; },
  };
  const session = storage();
  if (stored) session.setItem('pm.path', stored);
  const context = run('pm-path-context.js',
    { window, document, location, sessionStorage: session, MutationObserver });
  const get = async (name) => {
    const res = await window.fetch('../AutoGenerated/' + name);
    return { status: res.status, text: await res.text() };
  };
  return { get, window, observers, document, context, visits, session, onWindow };
}

async function assertWithheld(page, name = 'parameters.json') {
  const res = await page.get(name);
  assert.equal(res.status, 424, res.text);
  assert.equal(JSON.parse(res.text).status, 'NOT_EVALUABLE');
  assert.ok(!res.text.includes('MAIN'), res.text);
}

test('T3: sha mismatch is withheld, for a patched and for a "same" file', async () => {
  const bad = '0'.repeat(64);
  await assertWithheld(pathPage({ patch: patchFor({ files: { 'parameters.json': { base_sha256: bad, ops: [] } } }) }));
  await assertWithheld(pathPage({ patch: patchFor({ same: { 'parameters.json': bad } }) }));
});

test('T3: an unlisted or withheld file never gets main’s bytes, json or not', async () => {
  await assertWithheld(pathPage({ patch: patchFor({}) }));
  await assertWithheld(pathPage({ patch: patchFor({ withheld: { 'parameters.json': 'unverified' } }) }));
  const md = pathPage({ patch: patchFor({}), extra: { 'AutoGenerated/FORMULAS.md': 'MAIN' } });
  await assertWithheld(md, 'FORMULAS.md');
});

test('T3: an old /1 patch, a stale index, no patch and no index all withhold', async () => {
  const entry = { base_sha256: shaOf(MAIN_PARAMS), ops: [] };
  const files = { 'parameters.json': entry };
  await assertWithheld(pathPage({ patch: { schema: 'metaphysica.path_patch/1', path: ID, files } }));
  await assertWithheld(pathPage({ patch: patchFor({ files }), index: { stale: true } }));
  await assertWithheld(pathPage({ patch: null }));
  await assertWithheld(pathPage({ patch: patchFor({ files }), index: null }));
});

test('T3: global files and the paths folder pass on every path', async () => {
  const page = pathPage({ patch: null, index: { stale: true } });
  assert.deepEqual(await page.get('path_graph.json'), { status: 200, text: '{"graph":1}' });
  assert.equal((await page.get('paths/index.json')).status, 200);
});

test('T3: listed files are patched, verified or the path’s own', async () => {
  const entry = {
    base_sha256: shaOf(MAIN_PARAMS), ops: [{ op: 'replace', path: '/v', value: 'PATH' }],
    volatile_ops: [{ op: 'add', path: '/at', value: 1 }],
  };
  const patched = pathPage({ patch: patchFor({ files: { 'parameters.json': entry } }) });
  assert.deepEqual(JSON.parse((await patched.get('parameters.json')).text), { v: 'PATH', at: 1 });
  const same = pathPage({ patch: patchFor({ same: { 'parameters.json': shaOf(MAIN_PARAMS) } }) });
  assert.equal((await same.get('parameters.json')).text, MAIN_PARAMS);
  const url = 'paths/' + ID + '/files/build_status.json';
  const own = pathPage({ patch: patchFor({ own: { 'build_status.json': url } }), extra: { ['AutoGenerated/' + url]: '{"own":1}' } });
  assert.equal((await own.get('build_status.json')).text, '{"own":1}');
});

test('main and an unknown id are served main unchanged', async () => {
  for (const query of ['', '?path=gone--x']) {
    const res = await pathPage({ patch: null, query }).get('parameters.json');
    assert.deepEqual(res, { status: 200, text: MAIN_PARAMS }, query);
  }
});

test('T15: a path page draws no image from AutoGenerated; main keeps them', () => {
  const imgs = () => [
    element('IMG', { src: '../AutoGenerated/images/g2.png', alt: 'G2' }),
    element('IMG', { src: 'images/static.svg' }),
  ];
  const onPath = imgs();
  pathPage({ patch: null, images: onPath });
  assert.ok(onPath[0].attrs.src.startsWith('data:image/svg+xml'));
  assert.equal(onPath[0].attrs.alt, 'plot not drawn for this path');
  assert.equal(onPath[1].attrs.src, 'images/static.svg');
  const onMain = imgs();
  pathPage({ patch: null, query: '', images: onMain });
  assert.equal(onMain[0].attrs.src, '../AutoGenerated/images/g2.png');
});

// ---------- T5: the bar, T8: unknown ids, and where the switcher mounts ----------

const NOGO = { is: true, kind: 'disabled', reasons: ['refuted by the dof count.'], certainty: 'certain' };
const ENTRY = { id: ID, label: 'f = o', status: 'disabled', kind: 'single' };

/** A page with a body, run until the index has loaded and the bar or chip is up. */
async function shown(options = {}, entry = ENTRY, index = {}) {
  const dom = options.dom ?? fakeDocument();
  const page = pathPage({ patch: null, ...options, dom, index: index && { paths: [entry], ...index } });
  await settle();
  return { ...page, body: dom.body, find: (s) => dom.querySelector(s) };
}

test('T5: bar text for a normal and a no-go entry', () => {
  const plain = core.barText(ENTRY, ID);
  assert.equal(plain.speculative,
    'Speculative, unvalidated model; a rank compares paths and validates none.');
  assert.match(plain.viewing, /^Viewing path f = o \(disabled\)\./);
  assert.equal(plain.nogo, null);
  assert.equal(core.barText({ ...ENTRY, nogo: NOGO }, ID).nogo,
    'No-go path: refuted by the dof count (certain). It is still run and checked. Nothing here is a prediction.');
  assert.equal(core.barText({ ...ENTRY, nogo: { is: true, reasons: [], certainty: null } }, ID).nogo,
    'No-go path: no reason recorded. It is still run and checked. Nothing here is a prediction.');
  assert.match(core.barText(null, ID).viewing, /^Viewing path f--o \(unknown\)/);
});

test('T5: the bar leads with the caveat and marks a no-go path', async () => {
  const plain = await shown();
  const bar = plain.find('.pm-path-bar');
  assert.ok(bar.textContent.startsWith('Speculative, unvalidated model;'), bar.textContent);
  assert.equal(bar.getAttribute('data-nogo'), null);
  const nogo = await shown({}, { ...ENTRY, nogo: NOGO });
  const red = nogo.find('.pm-path-bar');
  assert.equal(red.getAttribute('data-nogo'), 'true');
  assert.match(red.style.cssText, /background:#6b1220;color:#ffffff;.*#ff6b6b/);
  assert.match(red.textContent, /No-go path: refuted by the dof count \(certain\)/);
  assert.equal(nogo.find('.pm-path-why').href, SITE + 'Pages/paths.html#' + ID);
});

test('T5: print keeps a static bar and drops the chip and switcher', async () => {
  const css = (await shown()).find('style').textContent;
  assert.match(css, /@media print\{\.pm-path-bar[^{]*\{[^}]*position:static!important/);
  assert.match(css, /\.pm-path-chip,\.pm-path-switcher\{display:none!important\}/);
  assert.match(css, /color:#000!important;background:transparent!important/);
});

test('T5: on a phone the bar scrolls away instead of covering the page', async () => {
  const css = (await shown()).find('style').textContent;
  assert.match(css, /@media \(max-width:768px\)\{\.pm-path-bar\{position:static!important\}/);
});

const unknownNotice = (page) => page.find('.pm-path-unknown')?.textContent ?? null;
const says = (id) => 'Path ' + id + ' is not in this build; showing main';

test('T8: an unknown id from the query or from storage is named; main is shown', async () => {
  for (const options of [{ query: '?path=gone--x' }, { query: '', stored: 'gone--x' }]) {
    const page = await shown(options);
    assert.equal(unknownNotice(page), says('gone--x'));
    assert.equal(page.find('.pm-path-unknown').getAttribute('role'), 'status');
    assert.ok(page.find('.pm-path-chip'));
    assert.equal(page.find('.pm-path-bar'), null);
    assert.equal((await page.get('parameters.json')).text, MAIN_PARAMS);
  }
  assert.equal(unknownNotice(await shown({ query: '' })), null);
});

test('T8: a retired id says its option is now the default', async () => {
  const page = await shown({ query: '?path=old--x' }, ENTRY, { retired: ['old--x'] });
  assert.equal(unknownNotice(page), says('old--x') + '. Its option is now the default.');
});

test('T8: a malformed id shows main over a stored path, cut to 80 characters', async () => {
  const bad = '<b>' + 'x'.repeat(200);
  const page = await shown({ query: '?path=' + bad, stored: ID });
  assert.equal(unknownNotice(page), says(bad.slice(0, 80)));
  assert.equal(page.find('.pm-path-bar'), null);
  assert.equal(page.window.PMPath.current(), 'main');
  assert.equal((await page.get('parameters.json')).text, MAIN_PARAMS);
});

test('T8: a malformed stored id is reported once, then forgotten', async () => {
  const page = await shown({ query: '', stored: 'Bad Id' });
  assert.equal(unknownNotice(page), says('Bad Id'));
  assert.equal(page.session.getItem('pm.path'), null);
});

test('T8: a failed index keeps the path selected and withholds', async () => {
  const page = await shown({}, ENTRY, null);
  assert.equal(unknownNotice(page), null);
  assert.equal(page.window.PMPath.current(), ID);
  await assertWithheld(page);
});

/** Run the script element the context appended, as a browser would. */
async function loadSwitcher(page) {
  const script = page.document.head.querySelector('script');
  assert.equal(script.src, SITE + 'js/pm-path-switcher.js');
  const file = new URL('../../src/metaphysica/website/js/pm-path-switcher.js', import.meta.url);
  vm.runInContext(readFileSync(file, 'utf8'), page.context);
  script.fire('load');
  await settle();
}

function addSlot(page) {
  const slot = page.document.createElement('div');
  slot.className = 'pm-path-slot';
  return page.body.appendChild(slot);
}

const switchers = (page) => page.document.documentElement.querySelectorAll('.pm-path-switcher').length;

test('T17: mounts once in the header slot, and choosing navigates to ?path=', async () => {
  const page = await shown({ query: '' });
  const slot = addSlot(page);
  await loadSwitcher(page);
  page.document.fire('pm-header-ready');
  page.onWindow.load();
  assert.equal(switchers(page), 1);
  assert.ok(slot.querySelector('.pm-path-switcher'));
  const select = slot.querySelector('select');
  select.value = ID;
  select.fire('change');
  assert.deepEqual(page.visits, [SITE + 'Pages/p.html?path=' + ID]);
  assert.equal(page.session.getItem('pm.path'), ID);
  select.value = 'main';
  select.fire('change');
  assert.equal(page.visits[1], SITE + 'Pages/p.html');
});

test('T17: before window load it waits; without a slot it goes in the bar or by the chip', async () => {
  for (const [query, inBar] of [['?path=' + ID, true], ['', false]]) {
    const page = await shown({ query, dom: fakeDocument({ readyState: 'interactive' }) });
    await loadSwitcher(page);
    assert.equal(switchers(page), 0, 'waits for the header');
    page.onWindow.load();
    await settle();
    assert.equal(switchers(page), 1);
    const host = page.find('.pm-path-host');
    assert.equal(host.parentNode, inBar ? page.find('.pm-path-bar') : page.body);
    if (!inBar) assert.match(host.style.cssText, /position:fixed/);
    const slot = addSlot(page);
    page.document.fire('pm-header-ready');
    assert.equal(host.parentNode, slot, 'a late header takes the switcher');
    assert.equal(switchers(page), 1);
  }
});
