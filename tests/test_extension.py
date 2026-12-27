import unittest

from mopidy.ext import Registry

from mopidy_mobile import Extension


class ExtensionTest(unittest.TestCase):
    def test_get_default_config(self):
        ext = Extension()
        config = ext.get_default_config()
        self.assertIn("[mobile]", config)
        self.assertIn("enabled = true", config)

    def test_get_config_schema(self):
        ext = Extension()
        schema = ext.get_config_schema()
        self.assertIn("title", schema)
        self.assertIn("ws_url", schema)

    def test_setup(self):
        ext = Extension()
        registry = Registry()
        ext.setup(registry)
        apps = [{"name": ext.ext_name, "factory": ext.factory}]
        self.assertEqual(list(registry["http:app"]), apps)
