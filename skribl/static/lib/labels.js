/* WORDS IN A BUTTON SIT IN THE MIDDLE BY THEIR CAPITALS, in any font.
 *
 * The owner, from the phone: "Make your first Skribl doesn't look centered
 * vertically in the button", then: "if this happened here, it happened all
 * over?" It had. A flex-centred button centres its label's LINE BOX, and where
 * the capitals sit inside that box depends on the font's ascent and descent:
 * harness/check_centring.py found word labels 1-2.5px high across Pad, Flip,
 * the Library and the Gallery. Trimmed to cap height and baseline (text-box,
 * as the recording clock is), the box IS the capitals, and centring it centres
 * them -- in Segoe UI and SF as in the faces this box has.
 *
 * Trim applies to a text box, not to a flex container, so each label needs its
 * own element. This gives it one: a word written straight into a control is
 * moved into <span class="lbl"> (the same text node, so code holding it still
 * updates it), and a label set later (textContent = ...) is wrapped as it
 * lands. The rule is labels.css .lbl, and it works in a flex control (the
 * span is the item) and a block one (the span is the line, top-aligned);
 * where text-box is unsupported, nothing changes. A label that already has
 * its own span is marked .lbl-own instead (trimmed, its display untouched).
 * Left alone: a control with more than one piece of text, a tile with its
 * mark above its word, and a control already trimmed by its own rule.
 */
(function (global) {
  'use strict';
  var doc = global.document;
  var SEL = 'button, a.make, [role="button"], [role="tab"]';

  var cs = function (el) { return global.getComputedStyle(el); };
  // A label already in its own span: words only (a nested span for a longer
  // wording is fine), no mark inside it, and not already trimmed.
  // (A span taken out of the flow -- read to a screen reader only, or a badge
  // pinned to a corner -- is not the label.)
  function wordsOnly(el) {
    return el.tagName === 'SPAN' && !el.querySelector('svg, img') && /\S/.test(el.textContent)
      && !/absolute|fixed/.test(cs(el).position);
  }

  /* WHAT A CONTROL NEEDS, worked out and not done: a function that does it, or
     nothing. The reading and the writing are apart (wrapAll, below). */
  function plan(el) {
    if (!el || el.nodeType !== 1 || !el.matches(SEL)) return null;
    var texts = [], words = [];
    for (var n = el.firstChild; n; n = n.nextSibling) {
      if (n.nodeType === 3 && /\S/.test(n.nodeValue)) texts.push(n);
      else if (n.nodeType === 1 && !/^(svg|img)$/i.test(n.tagName) && /\S/.test(n.textContent)) words.push(n);
    }
    // ONE label, or leave it: words mixed with inline elements (a sentence
    // with a bold word in it) would stop breaking where they should.
    if (texts.length + words.length !== 1) return null;
    if (words.length && words[0].classList.contains('lbl')) return null;   // wrapped here already
    // A tile with its mark ABOVE its word is not a centred line, and a control
    // already trimmed by its own rule (Flip's hold badge) is done. A pill's
    // option that keeps its bold word's room (data-bold, Four Looks' 11 A)
    // stacks only that unseen room under its word: still one centred line, so
    // it keeps its span.
    var st = cs(el);
    if (/flex/.test(st.display) && /column/.test(st.flexDirection) && !el.hasAttribute('data-bold')) return null;
    if (st.textBoxTrim === 'trim-both') return null;
    if (texts.length) return function () {
      var s = doc.createElement('span');
      s.className = 'lbl';
      el.insertBefore(s, texts[0]);
      s.appendChild(texts[0]);   // the same node: code holding it still updates it
    };
    if (wordsOnly(words[0]) && !words[0].classList.contains('lbl-own')
        && cs(words[0]).textBoxTrim !== 'trim-both') return function () {
      words[0].classList.add('lbl-own');   // trimmed, its own display kept (its own rule may hide it)
    };
    return null;
  }
  /* EVERY ONE IS READ, THEN EVERY ONE WRITTEN (Dec 26). Read and written one
     control after another, each write made the next read work the page's
     style out again: some two hundred times as an editor opened, a sixth to a
     quarter of a second of a slow phone before it could be drawn on. Each
     control once, however many times a batch of changes names it. */
  function wrapAll(els) {
    var todo = [];
    els.forEach(function (el) { var w = plan(el); if (w) todo.push(w); });
    todo.forEach(function (w) { w(); });
  }
  /* WHAT IS NOT SHOWN YET WAITS (Jan 1; FUTURE.md 18b). Most of an editor's
     controls are in drawers that are shut, and a style asked for in there is
     worked out on the spot, one control at a time: a tenth of a second of a
     slow phone at every open, for words nobody could see. Those are done once
     the page is up, in its idle moments, a few at a time; and a drawer opened
     before its turn has its own done as it opens, before it is painted. */
  var later = new Set(), asked = false;
  function some(els) {
    var now = new Set();
    els.forEach(function (el) { if (el.closest('[hidden]')) later.add(el); else { later.delete(el); now.add(el); } });
    wrapAll(now);
    if (later.size) soon();
  }
  function soon() {
    if (asked) return;
    asked = true;
    var go = function () { if (global.requestIdleCallback) global.requestIdleCallback(rest, { timeout: 4000 }); else global.setTimeout(rest, 300); };
    if (doc.readyState === 'complete') go(); else global.addEventListener('load', go, { once: true });
  }
  function rest() {
    asked = false;
    var few = new Set();
    later.forEach(function (el) { if (few.size < 20) { later.delete(el); if (el.isConnected) few.add(el); } });      // (one taken off the page has no style to read: put back, it is seen again)
    wrapAll(few);
    if (later.size) soon();
  }
  function under(root, els) {
    if (root.nodeType !== 1) return;
    if (root.matches(SEL)) els.add(root);
    root.querySelectorAll(SEL).forEach(function (el) { els.add(el); });
  }
  /* WHERE IT WORKS. On Skribl's own pages, the whole page. On a host's page
     that holds a piece of Skribl (the Gallery section's assets, after v330),
     the script tag names that piece (data-skribl-scope, a selector), and only
     the labels inside it are touched: the host's own buttons keep their words
     exactly as the host wrote them. Read now, while this script is the one
     running. */
  var scope = doc.currentScript && doc.currentScript.getAttribute('data-skribl-scope');
  function start() {
    var roots = scope ? [].slice.call(doc.querySelectorAll(scope)) : [doc.body];
    roots.forEach(function (root) {
      var first = new Set();
      under(root, first);
      some(first);
      new MutationObserver(function (list) {
        var els = new Set();
        for (var i = 0; i < list.length; i++) {
          var m = list[i], t = m.target;
          if (m.type === 'attributes') {      // shown, and some of what is in it still to be done
            if (later.size && !t.hidden) later.forEach(function (el) { if (t.contains(el)) els.add(el); });
            continue;
          }
          if (t.nodeType === 1 && t.matches(SEL)) els.add(t);
          for (var j = 0; j < m.addedNodes.length; j++) under(m.addedNodes[j], els);
        }
        some(els);
      }).observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] });
    });
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', start); else start();
})(window);
