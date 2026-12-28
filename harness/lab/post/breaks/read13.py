CF = "skribl/static/lib/chromefade.js"
B = [
 ("cf-under", CF, "{ if (e.type !== 'pointerdown' || !o.stays || !e.target.closest(o.stays)) wake(); }", "{ wake(); }", "8"),
 ("cf-after", CF, "      root.addEventListener('click', any, true);\n      root.addEventListener('focusin', any);", "      root.addEventListener('focusin', any);", "8"),
 ("cf-stays", CF, " || o.stays && e.target.closest(o.stays)) return;", ") return;", "8"),
]
