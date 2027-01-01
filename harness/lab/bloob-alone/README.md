# A Bloob on its own: the pictures of Dec 31, evening

The page the owner was shown: https://claude.ai/artifact/KkReaXEZYZNgaTF62Ykr92 (its files are in `page/`).

Every picture is one of Blooby's real screens on a practice site (`harness/tools/practice_site.py FOLDER 5002 --dressed`), a phone's in the owner's own
frame (`harness/tools/ownphone.py`), with the new part drawn in. The words are the real letters, written by `lib/bloob.js` on paper of the size asked for.

    kit.py      paper(b, name, text, W, H, px, look, ground, clear): words on a paper, as a PNG
    art.py      the practice Gallery filled: eight drawings posted as art
    gen.py      light|dark phone|desk [make,open,write,post,home,few-a,few-b,few-c,gallery,back]

S and B at the top of kit.py say where the practice site is. To change what a picture shows, change its part of gen.py and run that name alone.
