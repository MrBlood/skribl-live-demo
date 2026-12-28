TS = "skribl/static/lib/twosides.js"; PC = "skribl/static/papertabs.css"; CF = "skribl/static/lib/chromefade.js"; FB = "skribl/static/lib/fullbar.js"
B = [
 ("ch-had", TS, "      box.addEventListener('pointerdown', function () { had = chosen(); }, true);\n", "", "5"),
 ("ch-clear", TS, "        if (had) global.getSelection().removeAllRanges();      // (a mouse has let go of them by itself; an iPhone keeps them)\n", "", "5"),
 ("ch-chosen", TS, "if (!e.detail || !had && !chosen()) return;", "if (!e.detail || !had) return;", "5"),
 ("ch-key", TS, "if (!e.detail || !had && !chosen()) return;", "if (!had && !chosen()) return;", "5"),
 ("ch-none", PC, "  -webkit-user-select: none; user-select: none; }      /* (the words", "  }      /* (the words", "5"),
 ("cf-stays", CF, " || o.stays && e.target.closest(o.stays)) return;", ") return;", "8"),
 ("fb-stays", FB, " stays: '[data-skribl-two]',", "", "8"),
]
