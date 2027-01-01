"""Three Bloobs on the practice site, written with its own keys: one alone, one long, one in front of a drawing in Evening; and a drawing with words on its back. ids.json"""
from kit import *
from art import NIGHT, DOOR as DOORWAY
HILL = "The hill remembers\neveryone who sat on it\nand watched the moon."
LONG = "\n".join(["The hill remembers", "everyone who sat on it", "and watched the moon.", "And then it slept,", "its grass still warm", "where we had been,", "and the dark came down", "like somebody's coat", "laid over our knees,", "and nobody said", "that it was late,", "or cold, or time.", "We could hear the road", "a long way under us,", "and the one dog", "who always answers,", "and then not even him.", "So we stayed a while", "and were a hill too."])
LETTER = "I kept the door open\nall winter\nin case you came back\nas a bird."
ease = lambda t: t * t * (3 - 2 * t)      # noqa: E731
HILLS = [[(.05 + .9 * ease(i / 44), .8 - .2 * math.sin(ease(i / 44) * math.pi) ** 1.4 - .012 * math.sin(i / 3.1)) for i in range(45)], [(.79 + .075 * math.cos(-1.9 + a / 30 * 6.6), .25 + .075 * 1.1 * math.sin(-1.9 + a / 30 * 6.6)) for a in range(31)]]
DOOR = [[(.34, .2), (.335, .5), (.34, .82)], [(.34, .2), (.5, .18), (.66, .2)], [(.66, .2), (.668, .5), (.66, .82)], [(.3, .822), (.5, .828), (.72, .822)], [(.6, .52), (.606, .528), (.6, .536), (.594, .528), (.6, .52)]]
which = sys.argv[1:]; ids = json.load(open(OUT + "/ids.json")) if os.path.exists(OUT + "/ids.json") else {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for n, who, text, way, art, title in (("hill", "mira", HILL, None, None, "The hill"), ("long", "theo", LONG, None, None, "Up there, late"), ("evening", "juno", LETTER, "evening", DOORWAY, "All winter")):
        if which and n not in which: continue
        pg = phone(b, who=who, scale=1); fr = make(pg, "bloob"); pg.wait_for_timeout(400); write(pg, fr, text)
        if art: fr.evaluate("() => { document.activeElement.blur(); return skriblSide('skribl'); }"); pg.wait_for_timeout(1100); lines(pg, fr, art); done(fr); pg.wait_for_timeout(300)
        ids[n] = post(pg, fr, title, way); print(n, ids[n], flush=True); pg.context.close()
    if not which or "both" in which:
        pg = phone(b, who="theo", scale=1); fr = make(pg, "pad"); pg.wait_for_timeout(500); lines(pg, fr, NIGHT); done(fr); pg.wait_for_timeout(300)
        fr.evaluate("() => skriblSide('bloob')"); pg.wait_for_timeout(1100); write(pg, fr, "We stayed until\nthe grass was cold."); ids["both"] = post(pg, fr, "The hill at night"); print("both", ids["both"]); pg.context.close()
    json.dump(ids, open(OUT + "/ids.json", "w")); print(ids, ERR[:4]); b.close()
