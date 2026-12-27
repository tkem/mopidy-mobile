import os
import pathlib
import re

from mopidy import config, ext

__version__ = "1.11.0"


class Extension(ext.Extension):
    dist_name = "Mopidy-Mobile"
    ext_name = "mobile"
    version = __version__

    def get_config_schema(self):
        schema = super().get_config_schema()
        schema["title"] = config.String()
        schema["ws_url"] = config.String(optional=True)
        return schema

    def get_default_config(self):
        return config.read(pathlib.Path(__file__).parent / "ext.conf")

    def setup(self, registry):
        registry.add("http:app", {"name": "mobile", "factory": self.factory})

    def factory(self, config, core):
        from tornado.web import RedirectHandler

        from .web import IndexHandler, StaticHandler

        path = os.path.join(os.path.dirname(__file__), "www")
        # Only these files are templates; everything else, including
        # other HTML and JSON files, is served as a static file, which
        # also keeps request paths from leaving the www directory.
        templates = "|".join(re.escape(name) for name in IndexHandler.templates)
        return [
            (r"/", RedirectHandler, {"url": "index.html"}),
            (rf"/({templates})", IndexHandler, {"config": config, "path": path}),
            (r"/(.*)", StaticHandler, {"path": path}),
        ]
