import json
import os
import tempfile
import urllib.parse

import tornado.testing
import tornado.web

import mopidy_mobile
from mopidy_mobile import Extension
from mopidy_mobile.web import IndexHandler

WWW = os.path.join(os.path.dirname(mopidy_mobile.__file__), "www")


def make_app(title, ws_url):
    config = {"mobile": {"enabled": True, "title": title, "ws_url": ws_url}}
    return tornado.web.Application(Extension().factory(config, None))


class WebTest(tornado.testing.AsyncHTTPTestCase):
    def get_app(self):
        return make_app("Mopidy Mobile on $hostname", "")

    def test_root_redirects_to_index(self):
        response = self.fetch("/", follow_redirects=False)
        self.assertEqual(response.code, 301)
        self.assertEqual(response.headers["Location"], "index.html")

    def test_index(self):
        response = self.fetch("/index.html", headers={"Host": "music.local:6680"})
        self.assertEqual(response.code, 200)
        self.assertEqual(response.headers["Content-Type"], "text/html; charset=UTF-8")
        body = response.body.decode()
        self.assertIn("<title>Mopidy Mobile on music.local</title>", body)
        self.assertIn('data-web-socket-url=""', body)
        self.assertIn(f'data-version="{Extension.version}"', body)

    def test_manifest(self):
        response = self.fetch("/manifest.json", headers={"Host": "music.local"})
        self.assertEqual(response.code, 200)
        self.assertEqual(response.headers["Content-Type"], "application/manifest+json")
        manifest = json.loads(response.body)
        self.assertEqual(manifest["name"], "Mopidy Mobile on music.local")

    def test_static_file(self):
        response = self.fetch("/images/icon-72x72.png")
        self.assertEqual(response.code, 200)
        self.assertEqual(response.headers["Content-Type"], "image/png")

    def test_missing_files(self):
        for path in ("/nosuch.html", "/nosuch.json", "/nosuch.js", "/app/x.html"):
            with self.subTest(path=path):
                self.assertEqual(self.fetch(path).code, 404)

    def test_templates_outside_www_are_not_rendered(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            for name in ("secret.json", "secret.html", "index.html", "manifest.json"):
                filename = os.path.join(tmpdir, name)
                with open(filename, "w") as f:
                    f.write('{"secret": "{{ 6 * 7 }}"}')
                relpath = os.path.relpath(filename, WWW)
                for path in (
                    "/" + relpath,
                    "/" + urllib.parse.quote(relpath, safe=""),
                    "/" + relpath.replace("../", "%2e%2e/"),
                ):
                    with self.subTest(path=path):
                        response = self.fetch(path)
                        self.assertIn(response.code, (403, 404))
                        self.assertNotIn(b"secret", response.body)
                        self.assertNotIn(b"42", response.body)

    def test_only_known_templates_are_rendered(self):
        self.assertEqual(IndexHandler.templates, ("index.html", "manifest.json"))
        for name in IndexHandler.templates:
            with self.subTest(name=name):
                self.assertTrue(os.path.isfile(os.path.join(WWW, name)))


class WebConfigTest(tornado.testing.AsyncHTTPTestCase):
    def get_app(self):
        return make_app("Music on $hostname:$port", "ws://music.local:6680/mopidy/ws")

    def test_title_and_ws_url(self):
        response = self.fetch("/index.html", headers={"Host": "music.local:6680"})
        body = response.body.decode()
        self.assertIn("<title>Music on music.local:6680</title>", body)
        self.assertIn('data-web-socket-url="ws://music.local:6680/mopidy/ws"', body)

    def test_default_port(self):
        response = self.fetch("/manifest.json", headers={"Host": "music.local"})
        self.assertEqual(json.loads(response.body)["name"], "Music on music.local:80")

    def test_default_port_behind_proxy(self):
        for headers, port in (
            ({"X-Forwarded-Proto": "https"}, "443"),
            ({"X-Forwarded-Proto": "HTTPS, http"}, "443"),
            ({"X-Forwarded-Proto": "http"}, "80"),
            ({"X-Forwarded-Proto": "http, https"}, "80"),
            ({"X-Forwarded-Proto": ""}, "80"),
            ({"X-Scheme": "https"}, "443"),
            ({"X-Scheme": "https", "X-Forwarded-Proto": "http"}, "443"),
            ({"X-Scheme": "gopher"}, "80"),
        ):
            with self.subTest(headers=headers):
                headers["Host"] = "music.local"
                response = self.fetch("/manifest.json", headers=headers)
                title = json.loads(response.body)["name"]
                self.assertEqual(title, "Music on music.local:" + port)

    def test_port_behind_proxy(self):
        headers = {"Host": "music.local:8443", "X-Forwarded-Proto": "https"}
        response = self.fetch("/manifest.json", headers=headers)
        title = json.loads(response.body)["name"]
        self.assertEqual(title, "Music on music.local:8443")


class WebEscapingTest(tornado.testing.AsyncHTTPTestCase):
    title = 'Rock & Roll "live" <1> back\\slash'

    def get_app(self):
        return make_app(self.title, "")

    def test_manifest_title_is_json_encoded(self):
        response = self.fetch("/manifest.json")
        self.assertEqual(json.loads(response.body)["name"], self.title)

    def test_index_title_is_html_escaped(self):
        body = self.fetch("/index.html").body.decode()
        self.assertIn(
            "<title>Rock &amp; Roll &quot;live&quot; &lt;1&gt; back\\slash</title>",
            body,
        )
