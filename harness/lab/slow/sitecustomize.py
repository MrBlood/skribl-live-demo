"""A server that is slow for one file (SLOW_FILE, part of its path; SLOW_SECONDS): for asking what a page does about what is still on its way."""
import os
if os.environ.get("SLOW_FILE"):
    try:
        import time, flask
        real = flask.Flask.wsgi_app
        def wsgi_app(self, environ, start_response):
            if os.environ["SLOW_FILE"] in environ.get("PATH_INFO", ""):
                time.sleep(float(os.environ.get("SLOW_SECONDS", "20")))
            return real(self, environ, start_response)
        flask.Flask.wsgi_app = wsgi_app
    except ImportError:
        pass
