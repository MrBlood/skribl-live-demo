"""Back to your Studio, where the song could not be read that one time (the question whether the songs' table is there failed: a connection refused): what does the draft have, and where is the song afterwards?"""
from kit import *
import skribl.storage as st
raw = wav("unread", 200_000)
for fails in (False, True):
    clear(); pid = with_song(raw); real = st._sa.inspect; n = [0]
    st._songs_ready.clear()
    def once(*a, **k):
        n[0] += 1
        if n[0] <= int(os.environ.get("TIMES", "1")): raise sa.exc.OperationalError("connect", {}, Exception("connection refused"))
        return real(*a, **k)
    class S:
        def __getattr__(self, x): return once if x == "inspect" and fails else getattr(sa, x)
    st._sa = S(); code = studio(pid); st._sa = sa
    d = rows("select cast(payload_json as text) from skribl_drafts"); m = json.loads(d[0][0])["frames"][0].get("music") if d else None
    print(f"{NAME:10} {'the question failed once' if fails else 'as it should be'}: Studio {code}; the post {'there' if one('select 1 from social_posts where public_id = ?', pid) else 'gone'}; the draft's song: {str((m or {}).get('data'))[:34]!r}; the song's row there: {bool(one('select 1 from skribl_songs where key = ?', name(raw)))}", end="")
    other = with_song(wav("another", 50_000)); sql("update skribl_songs set kept_at = kept_at - interval '2 hours' where key = ?", name(raw)); delete(other)
    print(f"; an hour on, once another song has been let go: {bool(one('select 1 from skribl_songs where key = ?', name(raw)))}")
bye()
