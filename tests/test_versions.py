"""The dashboard's own scripts, styles and fonts are loaded with ?v=<version> so a tablet never keeps an old copy after an
update. Every such version must match manifest.json, so a release cannot ship with a forgotten one."""
import json
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "custom_components", "homie_dashboard")
FE = os.path.join(ROOT, "frontend")


class VersionedResourceTests(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "manifest.json"), encoding="utf-8") as f:
            self.version = json.load(f)["version"]

    def _read(self, *parts):
        with open(os.path.join(FE, *parts), encoding="utf-8") as f:
            return f.read()

    def test_local_resources_are_versioned(self):
        for page in ("index.html", "setup.html"):
            html = self._read(page)
            for m in re.finditer(r'(?:src|href)="([^"/:][^":]*\.(?:js|css)(?:\?[^"]*)?)"', html):
                with self.subTest(page=page, url=m.group(1)):
                    self.assertTrue(m.group(1).endswith("?v=" + self.version), m.group(1))

    def test_font_files_are_versioned(self):
        css = self._read("fonts", "fonts.css")
        urls = re.findall(r"url\(([^)]+)\)", css)
        self.assertTrue(urls)
        for u in urls:
            with self.subTest(url=u):
                self.assertTrue(u.endswith("?v=" + self.version), u)

    def test_dashboard_version_matches(self):
        m = re.search(r'const DASHBOARD_VERSION = "([^"]+)"', self._read("index.html"))
        self.assertEqual(m.group(1), self.version)
