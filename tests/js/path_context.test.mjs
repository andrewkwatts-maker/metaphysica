// node --test tests/js/path_context.test.mjs  (plain node:test, no dependencies)
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
import { createHash, webcrypto } from 'node:crypto';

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
function pathPage({ patch, index = {}, query = '?path=' + ID, extra = {}, images = [] }) {
  const files = {
    'AutoGenerated/parameters.json': MAIN_PARAMS,
    'AutoGenerated/path_graph.json': '{"graph":1}',
    ['AutoGenerated/paths/' + ID + '/patch.json']: JSON.stringify(patch ?? null),
    ...extra,
  };
  if (index) files['AutoGenerated/paths/index.json'] = JSON.stringify({ paths: [{ id: ID }], ...index });
  const observers = [];
  const root = { tagName: 'HTML', querySelectorAll: () => images };
  const location = { href: SITE + 'Pages/p.html' + query, search: query, origin: 'https://example.test' };
  class MutationObserver {
    constructor(fn) { this.fn = fn; observers.push(this); }
    observe() {}
    disconnect() {}
  }
  const document = {
    currentScript: { src: SITE + 'js/pm-path-context.js' }, documentElement: root,
    readyState: 'loading', addEventListener() {}, querySelector: () => null,
  };
  const window = { fetch: server(files), MutationObserver, crypto: webcrypto };
  run('pm-path-context.js', { window, document, location, sessionStorage: storage(), MutationObserver });
  const get = async (name) => {
    const res = await window.fetch('../AutoGenerated/' + name);
    return { status: res.status, text: await res.text() };
  };
  return { get, window, observers };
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
