import json
ST, RT, RM, RN, JS = "skribl/storage.py", "skribl/routes.py", "skribl/room.py", "social/running.py", "social/static/running.js"
def b(name, parts, *edits): return {"name": name, "parts": parts, "edits": [list(e) for e in edits]}
L = [
  b("in: nothing from before is ever moved by a play", "10", (RT, "        put_away(post)\n        return resp\n", "        return resp\n")),
  b("in: a refusal is an error for whoever plays it", "10", (ST, "    except (_sa.exc.DBAPIError, _sa.exc.InvalidRequestError):", "    except ZeroDivisionError:")),
  b("in: its row not taken, nor read again", "11", (ST, "            s.refresh(post, [\"payload_json\"], with_for_update=True)\n            if not _song_inside(post.payload_json, store):\n                return False\n", "")),
  b("in: read again, and not taken", "11", (ST, "s.refresh(post, [\"payload_json\"], with_for_update=True)", "s.refresh(post, [\"payload_json\"])")),
  b("in: taken back, and its row not waited for", "11", (ST, "        s.execute(_sa.select(SkriblPost.id).where(SkriblPost.id == post_id).with_for_update())\n", "")),
  b("in: before the answer is made, and not after", "11", (RT, "        put_away(post)\n        return resp\n", "        return resp\n"), (RT, "        body = {\n            \"id\": post.public_id,\n            \"title\": post.title,\n            \"caption\": post.caption,\n            \"hasAudio\": post.has_audio,", "        put_away(post)\n        body = {\n            \"id\": post.public_id,\n            \"title\": post.title,\n            \"caption\": post.caption,\n            \"hasAudio\": post.has_audio,"), (ST, "    except (_sa.exc.DBAPIError, _sa.exc.InvalidRequestError):", "    except _sa.exc.DBAPIError:")),
  b("in: not one at the least", "12", (ST, "        if n and time.monotonic() - began > seconds:", "        if time.monotonic() - began > seconds:")),
  b("in: one that is in two is counted as moved twice over", "12", (ST, "had = set(s.execute(_sa.select(SkriblPostMedia.media_key).where(SkriblPostMedia.post_id == post.id)).scalars())", "had = set()"), (ST, "~_sa.exists().where(SkriblPostMedia.post_id == SkriblPost.id, SkriblPostMedia.media_key == SkriblSong.key))", "SkriblPost.id > 0)")),
  b("in: anybody may press it", "13", (RN, "            return _json_error(\"stale\", 403)\n        _admin()\n        body", "            return _json_error(\"stale\", 403)\n        body")),
  b("in: any number will do", "13", (RN, "        if not isinstance(after, int) or isinstance(after, bool) or not 0 <= after < 2 ** 31:\n            return _json_error(\"bad\", 400)\n", "")),
  b("in: stopped, and nothing said", "13", (JS, "      .catch(function () { rest('It stopped with '", "      .catch(function () { return; rest('It stopped with '")),
  b("in: the numbers are left as they were", "13", (JS, "      return again().then(function () {", "      return Promise.resolve().then(function () {")),
  b("in: the room is not given back", "13", (RM, "                conn.execute(\"VACUUM\")\n", "                pass\n")),
  b("in: the line stays when there is nothing left", "13", ("social/templates/social/running.html", "    {% if s.songs %}\n    <ul class=\"keys run-songs\">", "    {% if true %}\n    <ul class=\"keys run-songs\">")),
]
json.dump(L, open('/tmp/claude-0/s/642407649465/scratchpad/breaks/in.json', 'w')); print(len(L))
