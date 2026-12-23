/**
 * Principia Metaphysica - path switcher (classic script, loaded by pm-path-context.js).
 *
 * A list of the built paths (metaphysica.paths/2) and a "change one fork" control.
 * Only built combinations can be shown.  Design:
 * docs/plan/programme/design/P9_PATH_BUILDS.md section 5.
 */
(function (root) {
  'use strict';

  var MAIN = 'main';
  var NOT_BUILT = 'This combination is not built; the owner can name it in named_paths.json';

  // ---------- pure core (also used by tests/js/path_switcher.test.mjs) ----------

  function has(obj, key) {
    return !!obj && Object.prototype.hasOwnProperty.call(obj, key);
  }

  function isNogo(entry) { return !!(entry.nogo && entry.nogo.is); }

  function nameOf(entry) {
    if (entry.label) return String(entry.label);
    if (entry.fork && entry.option) return entry.fork + ' = ' + entry.option;
    return String(entry.id);
  }

  function optionText(entry) {
    var parts = [nameOf(entry)];
    parts.push(typeof entry.rank === 'number' ? 'rank ' + entry.rank : 'not ranked');
    if (typeof entry.rows_scored === 'number' && typeof entry.rows_total === 'number') {
      parts.push(entry.rows_scored + ' of ' + entry.rows_total + ' rows');
    }
    if (isNogo(entry)) parts.push('no-go');
    return parts.join(' \u00b7 ');
  }

  function item(entry) {
    var title = isNogo(entry) ? (entry.nogo.reasons || [])[0] : entry.summary;
    return { id: entry.id, text: optionText(entry), title: title || '', disabled: false };
  }

  function deadItem(entry) {
    var reason = entry.reason || 'no reason recorded';
    return { id: entry.id, text: nameOf(entry), title: reason, disabled: true };
  }

  function groupKey(entry) {
    if (entry.id === MAIN) return MAIN;
    if (isNogo(entry)) return 'nogo';
    if (entry.kind === 'named') return 'named';
    var single = entry.kind === 'single' || entry.kind === 'repair';
    if (single && entry.deviation && entry.deviation.fork) return 'fork:' + entry.deviation.fork;
    return 'combo';
  }

  /** Ordered [{key, label, items}]; every index entry appears once; no empty group. */
  function groups(index) {
    var byKey = {};
    (index.paths || []).forEach(function (entry) {
      var key = groupKey(entry);
      (byKey[key] = byKey[key] || []).push(item(entry));
    });
    byKey.not_computed = (index.not_computed || []).map(deadItem);
    byKey.inactive = (index.inactive || []).map(deadItem);
    var forks = Object.keys(byKey).filter(function (k) { return k.indexOf('fork:') === 0; }).sort();
    var order = [[MAIN, 'Main'], ['named', 'Named paths']]
      .concat(forks.map(function (k) { return [k, 'Change one: ' + k.slice(5)]; }))
      .concat([['combo', 'Other combinations'], ['nogo', 'No-go (still run)'],
        ['not_computed', 'Not computed'], ['inactive', 'No effect at the default selection']]);
    return order.filter(function (g) { return byKey[g[0]] && byKey[g[0]].length; })
      .map(function (g) { return { key: g[0], label: g[1], items: byKey[g[0]] }; });
  }

  function findEntry(index, id) {
    var list = index.paths || [];
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }

  /** {fork: sorted options} of everything the index mentions. */
  function forkOptions(index) {
    var seen = {};
    function add(fork, option) {
      if (!fork || !option) return;
      if (!has(seen, fork)) seen[fork] = {};
      seen[fork][option] = true;
    }
    function addAll(map) {
      Object.keys(map || {}).forEach(function (fork) { add(fork, map[fork]); });
    }
    var main = findEntry(index, MAIN);
    addAll(main && main.selection);
    var others = (index.not_computed || []).concat(index.inactive || []);
    (index.paths || []).concat(others).forEach(function (e) { addAll(e.departures); });
    others.forEach(function (e) { add(e.fork, e.option); });
    var out = {};
    Object.keys(seen).sort().forEach(function (f) { out[f] = Object.keys(seen[f]).sort(); });
    return out;
  }

  function sameSelection(a, b) {
    var keys = Object.keys(a);
    return !!b && keys.length === Object.keys(b).length &&
      keys.every(function (k) { return has(b, k) && b[k] === a[k]; });
  }

  function refusal(text, offer) { return { id: null, text: text, offer: offer || null }; }

  /** Why main plus one changed fork has no path of its own. */
  function whyNotFromMain(index, fork, option) {
    var repair = (index.paths || []).filter(function (e) {
      return e.kind === 'repair' && e.deviation && e.deviation.fork === fork &&
        e.deviation.option === option;
    })[0];
    if (repair) {
      var added = Object.keys(repair.repair || {}).map(function (g) {
        return g + ' = ' + repair.repair[g];
      }).join(', ');
      return refusal('This option cannot run alone; it was built together with ' + added, repair.id);
    }
    var dead = (index.not_computed || []).concat(index.inactive || []).filter(function (e) {
      return e.fork === fork && e.option === option;
    })[0];
    return dead ? refusal(dead.reason || 'no reason recorded') : refusal(NOT_BUILT);
  }

  /** The built path equal to the current selection with one fork changed, or why none. */
  function changeOne(index, currentId, fork, option) {
    var from = findEntry(index, currentId);
    if (!from || !from.selection) return refusal(NOT_BUILT);
    var target = {};
    Object.keys(from.selection).forEach(function (k) { target[k] = from.selection[k]; });
    target[fork] = option;
    var hit = (index.paths || []).filter(function (e) {
      return sameSelection(target, e.selection);
    })[0];
    if (hit) return { id: hit.id };
    return currentId === MAIN ? whyNotFromMain(index, fork, option) : refusal(NOT_BUILT);
  }

  var core = {
    groups: groups, optionText: optionText, forkOptions: forkOptions, changeOne: changeOne,
    mount: mount
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = core;
  else root.PMPathSwitcher = core;

  // ---------- browser part ----------

  // Explicit colours throughout: the site is dark, the browser may prefer light.
  var DARK = 'background:#15151f;color:#f8f9fa;';
  var BOX = DARK + 'display:flex;flex-wrap:wrap;gap:.35rem .75rem;align-items:center;' +
    'max-width:100%;box-sizing:border-box;padding:.3rem .5rem;border-radius:6px;' +
    'font:12px/1.4 system-ui,sans-serif;text-align:left;';
  var FIELD = DARK + 'max-width:100%;min-width:0;border:1px solid #8b7fff;border-radius:4px;' +
    'padding:.15rem .3rem;font:inherit;';
  var BUTTON = 'cursor:pointer;background:#ffd93d;color:#1a1a1a;border:0;border-radius:4px;' +
    'padding:.15rem .6rem;font:inherit;';
  var LINK = 'color:#ffd93d;';

  function el(tag, css, text) {
    var e = document.createElement(tag);
    if (css) e.style.cssText = css;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function labelled(text, control) {
    var label = el('label', 'display:flex;flex-wrap:wrap;gap:.3rem;align-items:center;max-width:100%;');
    label.appendChild(el('span', '', text));
    label.appendChild(control);
    return label;
  }

  function choice(value, text) {
    var o = el('option', DARK, text);
    o.value = value;
    return o;
  }

  function go(api, id) {
    if (id === MAIN) api.returnToMain();
    else api.select(id);
  }

  function pathsLink(api) {
    var a = el('a', LINK, 'All paths');
    a.href = api.pathsUrl;
    return a;
  }

  function fill(select, list, current, showNogo) {
    select.textContent = '';
    list.forEach(function (g) {
      if (g.key === 'nogo' && !showNogo) return;
      var og = el('optgroup', DARK);
      og.label = g.label;
      g.items.forEach(function (it) {
        var o = choice(it.id, it.text);
        o.title = it.title;
        if (it.disabled) {
          o.disabled = true;
          o.style.cssText = 'background:#15151f;color:#a9adb5;';
        }
        o.selected = it.id === current;
        og.appendChild(o);
      });
      select.appendChild(og);
    });
  }

  function pathList(box, index, api) {
    var list = groups(index);
    var current = api.current();
    var nogo = list.filter(function (g) { return g.key === 'nogo'; })[0];
    var startShown = !!nogo && nogo.items.some(function (it) { return it.id === current; });
    var select = el('select', FIELD);
    fill(select, list, current, startShown);
    select.addEventListener('change', function () { go(api, select.value); });
    box.appendChild(labelled('Theory path', select));
    if (!nogo) return;
    var check = el('input', 'accent-color:#ffd93d;width:14px;height:14px;min-width:0;' +
      'min-height:0;flex:none;margin:0;padding:0;');
    check.type = 'checkbox';
    check.checked = startShown;
    check.addEventListener('change', function () { fill(select, list, current, check.checked); });
    box.appendChild(labelled('Show no-go paths (' + nogo.items.length + ')', check));
  }

  /** The text line and the offer button under "change one fork". */
  function answer(panel, index, api) {
    var line = el('span', 'flex-basis:100%;');
    line.setAttribute('aria-live', 'polite');
    var offer = el('button', BUTTON);
    offer.type = 'button';
    offer.style.display = 'none';  // site CSS overrides [hidden] on buttons
    var offered = null;
    offer.addEventListener('click', function () { go(api, offered); });
    panel.appendChild(line);
    panel.appendChild(offer);
    return function (result) {
      offered = result.offer;
      line.textContent = result.text;
      offer.style.display = offered ? '' : 'none';
      var entry = offered && findEntry(index, offered);
      offer.textContent = entry ? 'Open ' + nameOf(entry) : '';
    };
  }

  function changeFork(box, index, api) {
    var forks = forkOptions(index);
    var details = el('details', 'max-width:100%;');
    details.appendChild(el('summary', 'cursor:pointer;', 'Change one fork'));
    var panel = el('div', 'display:flex;flex-wrap:wrap;gap:.35rem .6rem;padding:.35rem 0;max-width:100%;');
    var fork = el('select', FIELD);
    var option = el('select', FIELD);
    Object.keys(forks).forEach(function (f) { fork.appendChild(choice(f, f)); });
    fork.value = Object.keys(forks)[0] || '';
    function options() {
      option.textContent = '';
      (forks[fork.value] || []).forEach(function (o) { option.appendChild(choice(o, o)); });
      option.value = (forks[fork.value] || [])[0] || '';
    }
    options();
    fork.addEventListener('change', options);
    var button = el('button', BUTTON, 'Go');
    button.type = 'button';
    panel.appendChild(labelled('Fork', fork));
    panel.appendChild(labelled('Option', option));
    panel.appendChild(button);
    var show = answer(panel, index, api);
    button.addEventListener('click', function () {
      var result = changeOne(index, api.current(), fork.value, option.value);
      if (result.id) go(api, result.id);
      else show(result);
    });
    details.appendChild(panel);
    box.appendChild(details);
  }

  /** Build the switcher in container; api: index(), current(), select, returnToMain, pathsUrl. */
  function mount(container, api) {
    var box = el('div', BOX);
    box.className = 'pm-path-switcher';
    container.appendChild(box);
    return Promise.resolve(api.index()).then(function (index) {
      if (!index) {
        box.appendChild(el('span', '', 'Path list unavailable'));
        box.appendChild(pathsLink(api));
        return;
      }
      pathList(box, index, api);
      changeFork(box, index, api);
      var note = el('span', '', 'Only combinations that were built can be shown. ');
      note.appendChild(pathsLink(api));
      box.appendChild(note);
    });
  }
})(typeof window !== 'undefined' ? window : globalThis);
