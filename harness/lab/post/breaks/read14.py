TS = "skribl/static/lib/twosides.js"
B = [("fs-tabs", TS, "    global.addEventListener('pointerdown', function (e) { if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e.stopPropagation(); }, true);\n", "", "8"),
 ("fs-asleep", TS, "if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e", "if (tabs.contains(e.target)) e", "8,3"),
 ("fs-tabsonly", TS, "if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e", "if (tabs.closest('.chrome-asleep')) e", "8")]
