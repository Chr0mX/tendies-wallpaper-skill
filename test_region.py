# -*- coding: utf-8 -*-
"""Regional-settings checks for tendies_kit. Needs no game art or fonts.  Run: python test_region.py"""
import os
import plistlib
import re
import tempfile
import unittest
import zipfile

from PIL import Image

import tendies_kit as k

TITLE_STYLE = "com.apple.posterkit.provider.instance.titleStyleConfiguration.plist"


def build_tiny(tmp):
    k.asset("test_fill.png", Image.new("RGBA", (16, 16), (40, 40, 60, 255)))
    bg = k.group("BACKGROUND"); bg.id = "background"
    bg.add(k.image_layer("Fill", "test_fill.png", w=k.S, h=k.S))
    fl = k.group("FLOATING"); fl.id = "floating"
    root = k.Layer("Root Layer", k.S, k.S, k.C, k.C).add(bg, fl)
    out = os.path.join(tmp, "t.tendies")
    k.package(k.build_caml(root), out, os.path.join(tmp, "build"))
    return out


def title_style(path):
    z = zipfile.ZipFile(path)
    name = next(n for n in z.namelist() if n.endswith(TITLE_STYLE))
    objects, root = k.keyed(plistlib.loads(z.read(name)))
    return root["alternateDateEnabled"], root["timeNumberingSystem"]


class RegionTests(unittest.TestCase):
    def setUp(self):
        self.saved = dict(k.REGION)

    def tearDown(self):
        k.REGION.clear(); k.REGION.update(self.saved)

    def test_default_is_singapore_12h(self):
        self.assertEqual(k.REGION["timezone"], "Asia/Singapore")
        self.assertEqual(k.preview_clock_text(), ("9:41", "Wed 28 Oct"))

    def test_24h_and_us_order(self):
        r = dict(k.REGION, hour_cycle=24, preview_date_order="mdy")
        self.assertEqual(k.preview_clock_text(r), ("09:41", "Wed Oct 28"))

    def test_afternoon_12h(self):
        r = dict(k.REGION, preview_sample=(2026, 10, 28, 21, 5))
        self.assertEqual(k.preview_clock_text(r)[0], "9:05")

    def test_bad_values_rejected(self):
        for bad in (dict(timezone="UTC+8"), dict(hour_cycle=6), dict(preview_date_order="ymd"),
                    dict(time_numbering_system="arab")):
            with self.assertRaises(ValueError, msg=str(bad)):
                k.validate_region(dict(k.REGION, **bad))

    def test_package_title_style_and_no_hardcoded_region(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_tiny(tmp)
            alt, numbering = title_style(out)
            self.assertIs(alt, False)
            self.assertEqual(numbering, plistlib.UID(0))          # null -> follow iOS
            k.REGION["alternate_date"] = True
            alt2, _ = title_style(build_tiny(tmp))
            self.assertIs(alt2, True)
            z = zipfile.ZipFile(out)
            blob = b"".join(z.read(n) for n in z.namelist() if not n.endswith("/") and not n.endswith(".png"))
            for pat in (rb"Asia/", rb"Singapore", rb"timezone", rb"TimeZone", rb"zh[-_]", rb"CST", rb"\+08"):
                self.assertIsNone(re.search(pat, blob), pat)

    def test_product_types_include_iphone_18_pro(self):
        self.assertIn("iPhone19,2", k.PRODUCT_TYPES)
        self.assertTrue(all(t in k.DEVICE_MODELS for t in k.PRODUCT_TYPES))
        self.assertEqual(k.product_types("iPhone 18 Pro Max"), ["iPhone19,3", "iPhone19,7"])
        with self.assertRaises(ValueError):
            k.product_types("iPhone 99")

    def test_product_types_none_writes_no_filter(self):
        saved = k.PRODUCT_TYPES
        try:
            for value, expect_key in ((None, False), (["iPhone19,2"], True)):
                k.PRODUCT_TYPES = value
                with tempfile.TemporaryDirectory() as d:
                    out = build_tiny(d)
                    z = zipfile.ZipFile(out)
                    name = next(n for n in z.namelist() if n.endswith("Wallpaper.plist"))
                    wp = plistlib.loads(z.read(name))
                    self.assertEqual("productTypes" in wp, expect_key)
                    if expect_key:
                        self.assertIn("iPhone19,2", wp["productTypes"])
        finally:
            k.PRODUCT_TYPES = saved


if __name__ == "__main__":
    unittest.main(verbosity=2)
