// A DOM just deep enough for the path bar and switcher tests.

class El {
  constructor(tagName) {
    Object.assign(this, { tagName: tagName.toUpperCase(), attrs: {}, childNodes: [], parentNode: null,
      style: {}, listeners: {}, className: '', own: '' });
  }
  get textContent() {
    return this.childNodes.length ? this.childNodes.map((c) => c.textContent).join('') : this.own;
  }
  set textContent(value) {
    this.childNodes.forEach((c) => { c.parentNode = null; });
    this.childNodes = [];
    this.own = String(value);
  }
  get firstChild() { return this.childNodes[0] ?? null; }
  insertBefore(child, ref) {
    if (this.own) {
      const text = Object.assign(new El('#text'), { own: this.own, parentNode: this });
      this.own = '';
      this.childNodes.push(text);
    }
    const old = child.parentNode;
    if (old) old.childNodes.splice(old.childNodes.indexOf(child), 1);
    const at = ref ? this.childNodes.indexOf(ref) : this.childNodes.length;
    this.childNodes.splice(at, 0, child);
    child.parentNode = this;
    return child;
  }
  appendChild(child) { return this.insertBefore(child, null); }
  getAttribute(n) { return n in this.attrs ? this.attrs[n] : null; }
  setAttribute(n, v) { this.attrs[n] = String(v); }
  addEventListener(type, fn) { (this.listeners[type] ??= []).push(fn); }
  fire(type) { (this.listeners[type] ?? []).forEach((fn) => fn({ type })); }
  /** All descendants matching a '.class' or tag selector (comma lists allowed). */
  all(selector) {
    const wanted = selector.split(',').map((s) => s.trim());
    const hit = (e) => wanted.some((s) => (s[0] === '.'
      ? e.className.split(' ').includes(s.slice(1)) : e.tagName === s.toUpperCase()));
    return this.childNodes.flatMap((c) => [...(hit(c) ? [c] : []), ...c.all(selector)]);
  }
  querySelector(selector) { return this.all(selector)[0] ?? null; }
  querySelectorAll(selector) { return this.all(selector); }
}

export function fakeDocument(extra = {}) {
  const documentElement = new El('html');
  const head = documentElement.appendChild(new El('head'));
  const body = documentElement.appendChild(new El('body'));
  const doc = new El('#document');
  return {
    documentElement, head, body, readyState: 'complete',
    createElement: (tag) => new El(tag),
    createTextNode: (text) => Object.assign(new El('#text'), { own: text }),
    querySelector: (s) => documentElement.querySelector(s),
    addEventListener: (t, fn) => doc.addEventListener(t, fn),
    fire: (t) => doc.fire(t),
    ...extra,
  };
}

/** Let pending promise chains and fetches finish. */
export async function settle() {
  for (let i = 0; i < 20; i++) await new Promise((r) => setImmediate(r));
}
