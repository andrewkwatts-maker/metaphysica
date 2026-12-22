// A cache written on one path must not be read on another (P9 W0).
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const JS = new URL('../../src/metaphysica/website/js/', import.meta.url);

function loadClass(file, name) {
  const store = new Map();
  const path = { id: 'main' };
  const localStorage = {
    getItem: (k) => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => store.set(k, String(v)),
  };
  const window = { PMPath: { current: () => path.id }, location: { pathname: '/' },
    addEventListener() {} };
  const document = { readyState: 'loading', addEventListener() {},
    querySelectorAll: () => [] };
  const ctx = vm.createContext({ window, document, localStorage, console,
    customElements: { define() {}, get() {} }, HTMLElement: class {}, setTimeout });
  const src = fs.readFileSync(new URL(file, JS), 'utf8');
  vm.runInContext(`${src}\nthis.__cls = ${name};`, ctx);
  return { cls: ctx.__cls, path, window };
}

for (const [file, name] of [['pm-formula-loader.js', 'PMFormulaLoader'],
  ['pm-beginner-guide-loader.js', 'PMBeginnerGuideLoader']]) {
  test(`${name}: each path has its own cache`, () => {
    const { cls, path, window } = loadClass(file, name);
    cls._setCache({ from: 'main' });
    assert.equal(cls._getCached().from, 'main');
    path.id = 'other';
    assert.equal(cls._getCached(), null);
    cls._setCache({ from: 'other' });
    path.id = 'main';
    assert.equal(cls._getCached().from, 'main');
    delete window.PMPath; // pages without the path script are main
    assert.equal(cls._getCached().from, 'main');
  });
}
