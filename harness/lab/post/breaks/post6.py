CO = "social/compose.py"
B = [("co-told", CO, '''    if me and not any(getattr(b, "skribl_current_user_id", lambda: None)() == me for b in current_app.blueprints.values()):
        return False
''', "", "1")]
