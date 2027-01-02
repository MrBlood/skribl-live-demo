"""The button pressed, whole, on a site as large as live's, with: nothing in its way | a transaction left open (as a backup holds one: repeatable read) | a write left open | the database's user not the tables' owner.
What the file holds after, what each answer says, what the card says. python3 open_tx.py plain,backup,write,notowner"""
from lib import *
P, MADE = load(); boss = P["boss"]; port = int(os.environ.get("PORT", 7110))
for how in sys.argv[1].split(","):
    url = copydb(); as_ = url
    if how == "notowner":
        role = "cold2_app"
        with psycopg.connect(url, autocommit=True) as c:
            if not c.execute("select 1 from pg_roles where rolname = %s", (role,)).fetchone(): c.execute(f"create role {role} login")
            c.execute(f"grant all on all tables in schema public to {role}"); c.execute(f"grant all on all sequences in schema public to {role}")
        as_ = url.replace("postgres@", role + "@")
    b = serve(MINE + "/mut" if os.environ.get("TREE") == "mut" else CHANGE, as_, port); was = letters_ = None
    print(f"== {how}: before", sizes(url), flush=True)
    early = None
    if how == "backup-from-before": early = psycopg.connect(url); early.execute("set transaction isolation level repeatable read"); early.execute("select count(*) from skribl_posts")
    o1 = press(b, boss, room=False); print("   songs moved:", told(o1)); print("   then", sizes(url), card(b, boss), flush=True); was = letters(url)
    hold = early
    if how == "backup": hold = psycopg.connect(url); hold.execute("set transaction isolation level repeatable read"); hold.execute("select count(*) from skribl_people" if False else "select count(*) from skribl_posts")
    if how == "write": hold = psycopg.connect(url); hold.execute("create table left_open (x int)")
    for go in range(int(os.environ.get("GOES", 2))):
        t = time.monotonic(); o = press(b, boss, songs=False); print(f"   pressed ({go + 1}):", told(o), f"{time.monotonic() - t:.1f} s"); print("   after it", sizes(url)); print("   the card", card(b, boss), flush=True)
    if hold: hold.rollback(); hold.close(); o = press(b, boss, songs=False); print("   let go, pressed again:", told(o), sizes(url), card(b, boss))
    print("   every row the same to the letter:", letters(url) == was, flush=True)
    b.stop(); dropdb(url)
