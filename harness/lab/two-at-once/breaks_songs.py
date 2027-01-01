"""The breaks of `verify_songsonce` (each song kept once, the first half): name -> (file, [(from, to)], the parts that should see it)."""
ST, CR, DE, DS = "skribl/storage.py", "skribl/creation.py", "skribl/deletion.py", "skribl/describing.py"
B = {
 "asked-in-the-middle": (ST, [("        s, keys = _session(), {k for k in keys or () if k}\n        if not keys or not songs_ready():\n            return\n", "        s, keys = _session(), {k for k in keys or () if k}\n        if not keys or not songs_ready():\n            return\n        s.flush()\n        return self.collect(s, keys) and None\n")], "10"),
 "at-a-savepoint": (ST, [("        if s.in_nested_transaction():      # (a savepoint's, and not yet the whole)\n            return\n", "")], "10"),
 "waits-for-a-song": (ST, [("q.with_for_update(skip_locked=True)", "q.with_for_update()")], "4,10"),
 "asked-once": (ST, [("_sa.delete(SkriblSong).where(SkriblSong.key.in_(there), unheld)", "_sa.delete(SkriblSong).where(SkriblSong.key.in_(there))")], "4,10"),
 "nobody-tells-it": (ST, [("    if keys:\n        store.let_go(keys)\n", "")], "3"),
 "left-behind-stays": (ST, [("_sa.or_(SkriblSong.key.in_(sorted(keys)), old)", "SkriblSong.key.in_(sorted(keys))")], "10"),
 "listens-once-only": (ST, [("        s.info.setdefault(\"skribl_let_go\", set()).update(keys)\n", "        s.info.setdefault(\"skribl_let_go\", set(keys))\n")], "3,10"),
 "put-before-the-post": (CR, [("    stored_payload, media_keys = (payload, []) if rides else externalise_payload(", "    stored_payload, media_keys = externalise_payload("), ("                if rides:\n                    stored_payload, media_keys = externalise_payload(payload, media_store, _iter_media_items)\n", "")], "10"),
 "not-weighed": (CR, [("    _weigh_carried(carried, payload, media_store)\n", "")], "10"),
 "in-their-own-order": (ST, [("        wanted.sort(key=store.name_of)\n", "        pass\n")], "10"),
 "kept-one-not-taken": (DE, [(".order_by(SkriblPost.id).with_for_update().all()", ".order_by(SkriblPost.id).all()")], "10"),
 "taken-back-unseen": (DE, [("    post = in_hand(public_id, author_id=author_id, require_author=require_author, delete_token=delete_token, leaving=True, whole=True)\n", "    post = _authorised_post(public_id, author_id, require_author, delete_token)\n")], "10"),
 "handed-an-address": (DS, [("    if not getattr(installed_store(), \"rides\", False):", "    if True:")], "1,7"),
}
