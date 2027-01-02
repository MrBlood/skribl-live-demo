S = "skribl/storage.py"
MUTS = {"N38 closes: thrown away at once, and the drawing moved on another": (S, "        s.connection().detach()", "        s.connection().invalidate()", "18"),
 "N39 closes: asked only where the pool is not its own": (S, 'if s.get_bind().dialect.name == "postgresql":\n        s.connection().detach()', 'if s.get_bind().dialect.name == "postgresql" and s.get_bind().pool.checkedin():\n        s.connection().detach()', "18")}
