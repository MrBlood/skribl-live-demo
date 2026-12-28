BL = "skribl/static/lib/bloob.js"; HP = "skribl/helppages.py"; H = "skribl/templates/skribl/_skribl_help.html"; E = "skribl/templates/skribl/skribl_editor.html"; F = "skribl/templates/skribl/skribl_flip.html"; CO = "social/compose.py"
B = [
 ("bl-inner", BL, "tall = Math.max(tall, W.innerHeight, v.height);", "tall = Math.max(tall, window.innerHeight, v.height);", "8"),
 ("h-post", H, "{% if not in_post|default(false) %}, on this device", "{% if true %}, on this device", "1"),
 ("h-goes", H, "{% if bloob == 'goes' %}When", "{% if false %}When", "1"),
 ("h-pad", E, " ~ ('-bloob' if bloob_goes else '') %}", " %}", "1"),
 ("h-flip", F, " ~ ('-bloob' if bloob_goes else '') %}", " %}", "1"),
 ("co-default", CO, 'v = os.environ.get("SKRIBL_SOCIAL_BLOOBS", "")', 'v = os.environ.get("SKRIBL_SOCIAL_BLOOBS", "0")', "1"),
 ("co-off", CO, 'not in ("0", "off", "false", "no")', 'not in ("off", "false", "no")', "1"),
]
