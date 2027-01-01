"""As it runs (nothing put in the table): one person, one at a time, what each thing takes, its reads and writes, and its most memory; and what 300 Deletes of a drawing with a song kept apart leave behind in the process."""
exec(open("alone.py").read().replace("bye()", ""))
if os.environ.get("SKRIBL_SONGS_ONCE") == "1":
    from sqlalchemy.event import registry as reg
    b = len(reg._key_to_collection)
    for i in range(300): delete(with_song(wav(f"lk {i}", 2000)))
    import gc; gc.collect(); print(f"{NAME:12} the listeners kept after 300 of them: {len(reg._key_to_collection) - b}; songs nobody holds: {len(orphans())}")
bye()
