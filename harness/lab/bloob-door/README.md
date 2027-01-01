# A Bloob's door, and its paper (Dec 31, evening)

The page the owner is shown is in `page/`. The door is the real thing, filmed (`doorfilm.py`, by harness/tools/clockfilm.py); the paper's size is drawn on the
real words' side (`sizes.py`): pulled by its lower edge, picked in Size or at the edge, and short or tall to begin with. `now.py` is Make as it was. All of them want a
practice site with the door open (`SKRIBL_SOCIAL_BLOOB_DOOR=1 python3 harness/tools/practice_site.py FOLDER 5002 --dressed`) and say at their top where it is.
`page.sh` puts the page together; `press.py chromium|webkit` presses every button of it.
