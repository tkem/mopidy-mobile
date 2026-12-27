import logging
import string

import tornado.web

from . import Extension

logger = logging.getLogger(__name__)


class StaticHandler(tornado.web.StaticFileHandler):
    def get(self, path, *args, **kwargs):
        version = self.get_argument("v", None)
        if version:
            logger.debug("Get static resource for %s?v=%s", path, version)
        else:
            logger.debug("Get static resource for %s", path)
        return super().get(path, *args, **kwargs)

    @classmethod
    def get_version(cls, settings, path):
        return Extension.version


class IndexHandler(tornado.web.RequestHandler):
    # the files in the www directory that are rendered as templates
    templates = ("index.html", "manifest.json")

    def initialize(self, config, path):
        ext_config = config[Extension.ext_name]
        self.__dict = {
            "ws_url": ext_config["ws_url"] or "",
            "version": Extension.version,
        }
        self.__path = path
        self.__title = string.Template(ext_config["title"])

    def get(self, path):
        if path not in self.templates:
            raise tornado.web.HTTPError(404)
        if path == "manifest.json":
            self.set_header("Content-Type", "application/manifest+json")
        return self.render(path, title=self.get_title(), **self.__dict)

    def get_title(self):
        hostname, sep, port = self.request.host.rpartition(":")
        if not sep or not port.isdigit():
            hostname, port = self.request.host, self.get_default_port()
        return self.__title.safe_substitute(hostname=hostname, port=port)

    def get_default_port(self):
        # Mopidy's HTTP server does not evaluate the headers of a reverse
        # proxy, which tell the protocol the client used
        headers = self.request.headers
        protocol = headers.get("X-Scheme") or headers.get("X-Forwarded-Proto")
        if protocol:
            protocol = protocol.split(",")[0].strip().lower()
        else:
            protocol = self.request.protocol
        return "443" if protocol == "https" else "80"

    def get_template_path(self):
        return self.__path

    def static_url(self, path, include_host=None, **kwargs):
        # URLs are relative to the page, so there is no host to include
        return StaticHandler.make_static_url(
            {"static_url_prefix": "", "static_path": self.__path}, path, **kwargs
        )
