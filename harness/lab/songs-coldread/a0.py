from lab import *
print("engine", OWN.engine, "songs kinds", STORE._kinds)
a = wav("x")
p = with_song(a)
print(p, sid_of(p), rows("select key, size from skribl_songs"), orphans())
N.SRV.shutdown()
