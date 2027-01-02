"""gunicorn as Render runs it (one process, eight threads), without the warm-up and the chains at each start (the rig runs those itself)."""
import os
threads = int(os.environ.get("GUNICORN_THREADS") or 8)
