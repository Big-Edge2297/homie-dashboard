"""Tests for the photo folder helpers (pure Python, no Home Assistant needed).

Run from the repository root:  python3 -m unittest discover -s tests -v
"""
import importlib.util
import os
import sys
import tempfile
import time
import types
import unittest
from urllib.parse import quote

ROOT = os.path.join(os.path.dirname(__file__), "..", "custom_components", "homie_dashboard")


def _load(name):
    pkg = sys.modules.get("homie_pkg")
    if pkg is None:
        pkg = types.ModuleType("homie_pkg")
        pkg.__path__ = [ROOT]
        sys.modules["homie_pkg"] = pkg
    spec = importlib.util.spec_from_file_location(f"homie_pkg.{name}", os.path.join(ROOT, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"homie_pkg.{name}"] = mod
    spec.loader.exec_module(mod)
    return mod


_load("const")
media = _load("media")


class ResolvePhotoTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = self._tmp.name
        for sub in ("photos/background", "car", "outside"):
            os.makedirs(os.path.join(self.d, sub))
        for f in ("photos/a.jpg", "photos/we ird.JPG", "photos/.hidden.jpg", "photos/note.txt", "outside/secret.png"):
            with open(os.path.join(self.d, f), "w") as fh:
                fh.write("x")
        os.symlink(os.path.join(self.d, "outside", "secret.png"), os.path.join(self.d, "photos", "link.png"))

    def tearDown(self):
        self._tmp.cleanup()

    def ok(self, kind, name):
        return media.resolve_photo(self.d, kind, name)

    def test_plain_image_is_served(self):
        self.assertTrue(self.ok("frame", "a.jpg").endswith("a.jpg"))
        self.assertIsNotNone(self.ok("frame", "we ird.JPG"))

    def test_traversal_and_odd_names_are_refused(self):
        for name in ("../outside/secret.png", "..\\a.jpg", "/etc/passwd.jpg", "a.jpg/", ".hidden.jpg", "", "..%2f..%2fx.jpg"):
            self.assertIsNone(self.ok("frame", name), name)

    def test_null_byte_is_refused_without_error(self):
        self.assertIsNone(self.ok("frame", "a.jpg\x00.png"))

    def test_symlink_to_outside_file_is_refused(self):
        self.assertIsNone(self.ok("frame", "link.png"))

    def test_wrong_extension_kind_or_folder(self):
        self.assertIsNone(self.ok("frame", "note.txt"))
        self.assertIsNone(self.ok("frame", "a.svg"))
        self.assertIsNone(self.ok("background", "a.jpg"))
        self.assertIsNone(self.ok("bogus", "a.jpg"))


class ListImagesTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs a file system that accepts any byte in a name")
    def test_names_that_cannot_be_linked_are_left_out(self):
        """One photo with an invalid name used to stop every dashboard from starting."""
        with tempfile.TemporaryDirectory() as d:
            photos = os.path.join(d, "photos")
            os.makedirs(photos)
            for name in (b"good.jpg", "caf\u00e9 \U0001f600 #1.jpg".encode(), b"bad\xff.png", b"tab\t.jpg", b"line\n.jpg"):
                open(os.path.join(os.fsencode(photos), name), "w").close()
            names = media.list_images(d)["frame"]
            self.assertEqual(names, ["caf\u00e9 \U0001f600 #1.jpg", "good.jpg"])
            for n in names:
                quote(n)   # must not raise

    def test_listing_follows_folder_changes(self):
        with tempfile.TemporaryDirectory() as d:
            for sub in ("photos/background", "car"):
                os.makedirs(os.path.join(d, sub))
            self.assertEqual(media.list_images(d)["frame"], [])
            open(os.path.join(d, "photos", "b.png"), "w").close()
            open(os.path.join(d, "photos", "A.jpg"), "w").close()
            self.assertEqual(media.list_images(d)["frame"], ["A.jpg", "b.png"])
            os.remove(os.path.join(d, "photos", "A.jpg"))
            self.assertEqual(media.list_images(d)["frame"], ["b.png"])

    def test_recent_changes_are_never_hidden_by_the_cache(self):
        with tempfile.TemporaryDirectory() as d:
            for sub in ("photos/background", "car"):
                os.makedirs(os.path.join(d, sub))
            photos = os.path.join(d, "photos")
            fixed = os.stat(photos).st_mtime_ns
            self.assertEqual(media.list_images(d)["frame"], [])
            open(os.path.join(photos, "a.png"), "w").close()
            os.utime(photos, ns=(fixed, fixed))   # same timestamp as before, as on a coarse file system clock
            self.assertEqual(media.list_images(d)["frame"], ["a.png"])

    def test_settled_folders_are_remembered(self):
        with tempfile.TemporaryDirectory() as d:
            for sub in ("photos/background", "car"):
                os.makedirs(os.path.join(d, sub))
            old = time.time_ns() - 60_000_000_000
            for sub in ("photos/background", "photos", "car"):
                os.utime(os.path.join(d, sub), ns=(old, old))
            photos = os.path.join(d, "photos")
            self.assertEqual(media.list_images(d)["frame"], [])
            open(os.path.join(photos, "a.png"), "w").close()
            os.utime(photos, ns=(old, old))
            self.assertEqual(media.list_images(d)["frame"], [])   # unchanged timestamp: the remembered list is used
            os.utime(photos, ns=(old + 1, old + 1))
            self.assertEqual(media.list_images(d)["frame"], ["a.png"])   # timestamp changed: listed again



class SignedUrlEncodingTests(unittest.TestCase):
    """Photo names with # ? % must keep their signature (Home Assistant's async_sign_path returns the path decoded)."""

    def _ha_sign(self, path):
        # What async_sign_path does with the path (homeassistant/components/http/auth.py): URL(path).path is decoded
        # yarl ships with Home Assistant but not on the plain CI runner; unquote decodes these names the same way
        try:
            from yarl import URL
            decoded = URL(path).path
        except ImportError:
            from urllib.parse import unquote
            decoded = unquote(path)
        return f"{decoded}?authSig=TOKEN", decoded

    def test_special_names_round_trip(self):
        from urllib.parse import quote, urlsplit, unquote
        for name in ["a#1.jpg", "what?.jpg", "100%.png", "x y (2).jpg", "Ελλάδα.jpg", "plain.jpg"]:
            path = f"/api/homie_dashboard/photos/frame/{quote(name)}"
            signed, claim = self._ha_sign(path)
            url = media.encode_signed_url(signed)
            parts = urlsplit(url)
            self.assertEqual(parts.fragment, "", name)            # nothing cut off as a fragment
            self.assertEqual(parts.query, "authSig=TOKEN", name)  # the signature reaches the server
            self.assertEqual(unquote(parts.path), claim, name)    # the server's decoded path matches the signed claim
            self.assertEqual(parts.path, path, name)              # same as the stable path the frontend uses as key


if __name__ == "__main__":
    unittest.main()
