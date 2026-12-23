// node --test tests/js/path_switcher.test.mjs  (T17; plain node:test, no dependencies)
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fakeDocument, settle } from './fake_dom.mjs';

const require = createRequire(import.meta.url);
const core = require('../../src/metaphysica/website/js/pm-path-switcher.js');

const DEFAULTS = { f: 'a', g: 'a' };
const single = (fork, option, extra = {}) => ({
  id: fork + '--' + option, kind: 'single', label: fork + ' = ' + option,
  departures: { [fork]: option }, selection: { ...DEFAULTS, [fork]: option },
  deviation: { fork, option }, nogo: { is: false, reasons: [] }, ...extra,
});
const INDEX = {
  paths: [
    { id: 'main', kind: 'main', label: 'Main', selection: DEFAULTS, departures: {}, rank: 1 },
    single('g', 'b', { rank: 4, rows_scored: 40, rows_total: 42 }),
    single('f', 'b', { rank: null }),
    single('f', 'c', { nogo: { is: true, reasons: ['refuted'] } }),
    single('g', 'c', {
      kind: 'repair', repair: { f: 'd' }, departures: { g: 'c', f: 'd' },
      selection: { f: 'd', g: 'c' },
    }),
    { id: 'two', kind: 'named', label: 'Two', selection: { f: 'b', g: 'b' }, departures: { f: 'b', g: 'b' } },
    { id: 'mix', kind: 'combo', selection: { f: 'b', g: 'c' }, departures: { f: 'b', g: 'c' } },
    { id: 'odd', kind: 'surprise', label: 'Odd' },
  ],
  not_computed: [{ id: 'f--e', fork: 'f', option: 'e', departures: { f: 'e' }, reason: 'step failed' }],
  inactive: [{ id: 'g--e', fork: 'g', option: 'e', reason: 'acts only when f = b' }],
};

test('T17: every entry is in exactly one group, in order', () => {
  const groups = core.groups(INDEX);
  assert.deepEqual(groups.map((g) => g.label), ['Main', 'Named paths', 'Change one: f',
    'Change one: g', 'Other combinations', 'No-go (still run)', 'Not computed',
    'No effect at the default selection']);
  const ids = groups.flatMap((g) => g.items.map((i) => i.id)).sort();
  const all = [...INDEX.paths, ...INDEX.not_computed, ...INDEX.inactive].map((e) => e.id).sort();
  assert.deepEqual(ids, all);
  const by = Object.fromEntries(groups.map((g) => [g.key, g.items]));
  assert.deepEqual(by.nogo.map((i) => i.id), ['f--c']);
  assert.deepEqual(by.combo.map((i) => i.id), ['mix', 'odd']);
  assert.deepEqual([by.not_computed[0].disabled, by.not_computed[0].title], [true, 'step failed']);
  assert.deepEqual([by.inactive[0].disabled, by.inactive[0].title], [true, 'acts only when f = b']);
  assert.deepEqual(core.groups({ paths: [] }), []);
});

test('T17: option text gives rank and rows, and never prints null', () => {
  assert.equal(core.optionText(INDEX.paths[1]), 'g = b · rank 4 · 40 of 42 rows');
  assert.equal(core.optionText(INDEX.paths[2]), 'f = b · not ranked');
  assert.equal(core.optionText(INDEX.paths[3]), 'f = c · not ranked · no-go');
  assert.equal(core.optionText({ id: 'x', rank: null, rows_scored: 3, rows_total: null }), 'x · not ranked');
});

test('T17: fork options come from main, departures and the unbuilt lists', () => {
  assert.deepEqual(core.forkOptions(INDEX), { f: ['a', 'b', 'c', 'd', 'e'], g: ['a', 'b', 'c', 'e'] });
});

test('T17: change one fork finds a match, or says why there is none', () => {
  const change = (from, fork, option) => core.changeOne(INDEX, from, fork, option);
  assert.deepEqual(change('main', 'f', 'b'), { id: 'f--b' });
  assert.deepEqual(change('f--b', 'g', 'b'), { id: 'two' });
  assert.deepEqual(change('main', 'g', 'c'), {
    id: null, offer: 'g--c',
    text: 'This option cannot run alone; it was built together with f = d',
  });
  assert.equal(change('main', 'f', 'e').text, 'step failed');
  assert.equal(change('main', 'g', 'e').text, 'acts only when f = b');
  const unbuilt = 'This combination is not built; the owner can name it in named_paths.json';
  assert.deepEqual(change('g--b', 'f', 'e'), { id: null, text: unbuilt, offer: null });
  assert.equal(change('g--b', 'g', 'c').text, unbuilt, 'a repair is only offered from main');
});

async function mounted(index, current = 'main') {
  globalThis.document = fakeDocument();
  const calls = [];
  const box = document.body;
  await core.mount(box, {
    index: async () => index, current: () => current, pathsUrl: 'paths.html',
    select: (id) => calls.push(id), returnToMain: () => calls.push('(main)'),
  });
  await settle();
  const options = () => box.querySelectorAll('option');
  const groupLabels = () => box.querySelectorAll('optgroup').map((g) => g.label);
  return { box, calls, options, groupLabels };
}

test('T17: no-go paths are counted and hidden until ticked', async () => {
  const view = await mounted(INDEX);
  const check = view.box.querySelector('input');
  assert.equal(check.parentNode.textContent, 'Show no-go paths (1)');
  assert.ok(!view.groupLabels().includes('No-go (still run)'));
  check.checked = true;
  check.fire('change');
  assert.ok(view.groupLabels().includes('No-go (still run)'));
  const onNogo = await mounted(INDEX, 'f--c');
  assert.equal(onNogo.box.querySelector('input').checked, true);
  assert.ok(onNogo.options().find((o) => o.value === 'f--c').selected);
});

test('T17: the list selects the current path and reports a choice', async () => {
  const view = await mounted(INDEX, 'g--b');
  assert.deepEqual(view.options().filter((o) => o.selected).map((o) => o.value), ['g--b']);
  const select = view.box.querySelector('select');
  for (const value of ['two', 'main']) {
    select.value = value;
    select.fire('change');
  }
  assert.deepEqual(view.calls, ['two', '(main)']);
  assert.equal(view.box.querySelector('a').href, 'paths.html');
  assert.match(view.box.textContent, /Only combinations that were built can be shown\./);
});

test('T17: the change-one control navigates, or explains and offers the repair', async () => {
  const view = await mounted(INDEX);
  const [, fork, option] = view.box.querySelectorAll('select');
  const [goButton, offer] = view.box.querySelectorAll('button');
  const choose = (f, o) => {
    fork.value = f;
    fork.fire('change');
    option.value = o;
    goButton.fire('click');
  };
  assert.equal(offer.style.display, 'none', 'no empty offer button');
  choose('g', 'c');
  assert.deepEqual(view.calls, []);
  assert.match(view.box.textContent, /built together with f = d/);
  assert.equal(offer.style.display, '');
  offer.fire('click');
  choose('f', 'b');
  assert.deepEqual(view.calls, ['g--c', 'f--b']);
});

test('T17: without an index the list says so and links to all paths', async () => {
  const view = await mounted(null);
  assert.equal(view.box.querySelector('select'), null);
  assert.match(view.box.textContent, /^Path list unavailable/);
  assert.equal(view.box.querySelector('a').href, 'paths.html');
});

test('T17: the header gives a slot first in its controls and announces itself', () => {
  const header = readFileSync(new URL('../../src/metaphysica/website/js/pm-header.js', import.meta.url), 'utf8');
  assert.match(header, /<div class="header-controls">\s*<div class="pm-path-slot"><\/div>/);
  assert.match(header, /document\.dispatchEvent\(new CustomEvent\('pm-header-ready'\)\)/);
});
