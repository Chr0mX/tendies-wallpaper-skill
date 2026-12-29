# -*- coding: utf-8 -*-
"""Checks scripts/ref_scan.py against a package our own kit builds. Run: python test_ref_scan.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts"))
import ref_scan                      # noqa: E402
import test_region as tr             # noqa: E402
import tendies_kit as k              # noqa: E402


class RefScanTests(unittest.TestCase):
    def scan_with(self, product_types):
        saved = k.PRODUCT_TYPES
        k.PRODUCT_TYPES = product_types
        try:
            with tempfile.TemporaryDirectory() as d:
                return ref_scan.scan(tr.build_tiny(d))
        finally:
            k.PRODUCT_TYPES = saved

    def test_reads_our_own_package(self):
        r = self.scan_with(["iPhone19,2"])
        self.assertEqual(r["wallpaper"]["type"], "ParameterizedCA")
        self.assertTrue(r["wallpaper"]["has_productTypes_key"])
        self.assertIn("iPhone19,2", r["wallpaper"]["productTypes"])
        self.assertTrue(r["hidden_configurableOptions"])
        self.assertTrue(any(b["clownfish_in_name"] for b in r["bundles"].values()))
        sizes = [a["size"] for bd in r["bundles"].values() for a in bd["assets"] if a["ext"] == "png"]
        self.assertIn((16, 16), sizes)

    def test_reports_missing_product_types_key(self):
        r = self.scan_with(None)
        self.assertFalse(r["wallpaper"]["has_productTypes_key"])

    def test_damaged_file_does_not_stop_the_survey(self):
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.tendies")
            open(bad, "wb").write(b"not a zip")
            self.assertEqual(ref_scan.main([bad]), 0)


class CamlTests(unittest.TestCase):
    def test_counts_animations_without_a_key_attribute(self):
        caml = ('<caml><CALayer id="a" name="L"><animations>'
                '<animation type="CAKeyframeAnimation" calculationMode="discrete" keyPath="contents" duration="4" repeatCount="inf"><values/></animation>'
                '<animation key="animation-0" type="CAKeyframeAnimation" keyPath="opacity" duration="2" repeatCount="inf"/>'
                '<p key="animation-1" type="CAKeyframeAnimation" keyPath="position.x" duration="3"/>'
                '</animations></CALayer>'
                '<LKStateTransitionElement targetId="a" key="opacity"><animation type="CASpringAnimation" keyPath="opacity"/></LKStateTransitionElement></caml>')
        r = ref_scan.scan_caml(caml)
        self.assertEqual(r["layer_animations"], 3)
        self.assertEqual(r["looping"], 2)
        self.assertEqual(r["frame_contents_anims"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
