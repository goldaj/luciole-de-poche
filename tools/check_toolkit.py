"""Check the shared Android and WebView subset of the native release QA."""
from types import ModuleType
from unittest.mock import patch
import tempfile

import qa

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

PIN = "523e0e49f1f8b31658f267d4bbf9733318e4a02c"
ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = os.environ.get("AGENT_TOOLKIT_DIR")


def blob(path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", TOOLKIT, "cat-file", "blob", PIN + ":" + path],
        env={**os.environ, "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1"},
    )


def entry(capability, path):
    catalog = json.loads(blob("catalog/capabilities.json"))
    if not any(item["id"] == capability and item["status"] == "available"
               and path in item["entrypoints"] for item in catalog["capabilities"]):
        raise ValueError(f"Missing pinned entry: {capability}")
    return blob(path)


ANDROID = {
    "gradle_required": ["compileSdk 36", "targetSdk 36", "versionCode 133",
                        "versionName '4.0.0'", "billing:9.1.0", "store {", "devLocal {"],
    "gradle_minimum_counts": {"BILLING_ENABLED', 'false'": 2, "LOCAL_TEST_MODE', 'false'": 2},
    "manifest_required": ['android:usesCleartextTraffic="false"', 'android:appCategory="game"',
                          "android.permission.INTERNET"],
}
WEB = {
    "scripts": ["js/" + name for name in qa.JS_ORDER],
    "forbid_disabled_zoom": True,
    "media_dirs": {"svg": ["img"], "ogg": [".", "audio", "audio/sfx", "audio/music", "audio/ambience"]},
}


def checker(capability, name):
    path = "tools/mobile-qa/android/" + name + ".py"
    module = ModuleType(name)
    exec(compile(entry(capability, path), path, "exec"), module.__dict__)
    return module.check


@unittest.skipUnless(TOOLKIT, "local toolkit needed")
class MobileParity(unittest.TestCase):
    def test_android(self):
        check = checker("android-source-qa", "android_source_check")
        gradle, manifest = qa.read(qa.APP_GRADLE), qa.read(qa.MANIFEST)
        cases = [(gradle, manifest, True)]
        for marker in ANDROID["gradle_required"] + list(ANDROID["gradle_minimum_counts"]):
            cases.append((gradle.replace(marker, ""), manifest, False))
        for marker in ANDROID["manifest_required"]:
            cases.append((gradle, manifest.replace(marker, ""), False))
        for build, xml, valid in cases:
            with patch.object(qa, "read", side_effect={qa.APP_GRADLE: build, qa.MANIFEST: xml}.__getitem__), \
                    patch.object(qa, "ERRORS", []):
                qa.check_android_release_config()
                self.assertEqual(not qa.ERRORS, valid)
            self.assertEqual(not check(build, xml, ANDROID), valid)

    def test_webview(self):
        check = checker("mobile-webview-qa", "webview_qa")
        with patch.object(qa, "ERRORS", []):
            qa.check_javascript()
            qa.check_web_shell()
            qa.check_asset_references()
            self.assertEqual(qa.ERRORS, [])
        self.assertEqual(check(qa.ASSETS, WEB), [])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "js").mkdir()
            for script in WEB["scripts"]:
                (root / script).write_text("", encoding="utf-8")
            html = qa.read(qa.INDEX_HTML)
            first, second = WEB["scripts"][:2]
            swapped = html.replace(first, "PLACEHOLDER").replace(second, first).replace("PLACEHOLDER", second)
            for changed in [swapped, html + " user-scalable=no", html.replace(first, "")]:
                temporary = root / "index.html"
                temporary.write_text(changed, encoding="utf-8")
                with patch.object(qa, "INDEX_HTML", temporary), patch.object(qa, "ERRORS", []):
                    qa.check_web_shell()
                    self.assertTrue(qa.ERRORS)
                self.assertTrue(check(root, WEB))


if __name__ == "__main__":
    if not TOOLKIT:
        sys.exit("Set AGENT_TOOLKIT_DIR to a trusted local clone")
    unittest.main(verbosity=2)
