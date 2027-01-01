from lab import *
import io, subprocess
with_song(wav("r", 200_000))
env = dict(os.environ, DATABASE_URL=OWN.url)
r = subprocess.run([sys.executable, "-B", "-m", "skribl.mediareport"], cwd=TREE, env=env, capture_output=True, text=True); print((r.stdout + r.stderr)[:1500])
N.SRV.shutdown()
