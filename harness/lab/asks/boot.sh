export DATABASE_URL=sqlite:////tmp/asks.db SKRIBL_RATE_MAX_POSTS=100000 SKRIBL_BASE=http://127.0.0.1:5001
python -c "from app import app, db; app.app_context().push(); db.create_all()"
nohup python -m flask --app app run --port 5001 --no-reload > /tmp/server.log 2>&1 &
for _ in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:5001/api/skribls && break; sleep .5; done
