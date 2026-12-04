import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import update_service_rules as sync

EH_DOMAINS = [
    "e-hentai.org", "ehgt.org", "ehwiki.org", "exhentai.org", "hath.network", "hentaiverse.org"
]
PICACG_DOMAINS = [
    "bikaa.xyz", "bikac.xyz", "bikaios.xyz", "diwodiwo.xyz", "manhuabika.com",
    "picacgp.com", "picacgy.com", "picacn.xyz", "picacomic.com", "picacomic.xyz", "wikawika.xyz",
]
EH_TEXT = "# Domains\n" + "\n".join(f"DOMAIN-SUFFIX,{name}" for name in EH_DOMAINS[::-1])
PICACG_TEXT = "\n".join(PICACG_DOMAINS[::-1]) + """
# Ignore the exact advertising hosts; retain the base suffix for image traffic.
full:ad-channel.diwodiwo.xyz @ads
full:ad-display.diwodiwo.xyz @ads
"""
NOW = "2026-12-04 12:00:00"
LATER = "2026-12-11 12:00:00"


def body(content):
    return [line for line in content.decode().splitlines() if not line.startswith("#")]


class ParsingTests(unittest.TestCase):
    def test_ehgallery_sort_and_deduplicate(self):
        extra = "\ndomain-suffix, EHGT.ORG # duplicate"
        self.assertEqual(sync.parse_ehgallery(EH_TEXT + extra), EH_DOMAINS)

    def test_picacg_skip_ads_but_keep_resources(self):
        self.assertEqual(sync.parse_picacg(PICACG_TEXT + "\ndomain:PICACGP.COM"), PICACG_DOMAINS)

    def test_bad_ehgallery_data(self):
        for value in ("", "<html>down</html>", "DOMAIN-SUFFIX,e-hentai.org", EH_TEXT + "\nIP-CIDR,1.2.3.0/24"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                sync.parse_ehgallery(value)

    def test_bad_picacg_data(self):
        for value in ("", "<html>down</html>", "diwodiwo.xyz",
                      PICACG_TEXT + "\ninclude:other",
                      PICACG_TEXT + "\nfull:example.com",
                      PICACG_TEXT + "\n*.example.com",
                      PICACG_TEXT + "\nfoo.example.com bad-attr"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                sync.parse_picacg(value)


class GenerationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "rule"
        for client in ("Clash", "Loon", "QuantumultX"):
            (self.root / client).mkdir(parents=True)
        self.feeds = {sync.EH_SOURCE: EH_TEXT, sync.PICACG_SOURCE: PICACG_TEXT}
        self.output = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.output))

    def run_update(self, updated=NOW, fetch=None):
        sync.update_rules(self.root, fetch or self.feeds.__getitem__, updated)

    def snapshot(self):
        return {
            path.relative_to(self.root): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.root.glob("*/*.list")
        }

    def test_entry_logic_writes_six_native_rule_files(self):
        self.run_update()
        files = self.snapshot()
        self.assertEqual(len(files), 6)
        for client in ("Clash", "Loon"):
            self.assertEqual(
                body(files[Path(client, "EHGallery.list")][0]),
                [f"DOMAIN-SUFFIX,{name}" for name in EH_DOMAINS]
                + ["IP-CIDR,178.175.128.0/21,no-resolve"],
            )
            self.assertEqual(
                body(files[Path(client, "Picacg.list")][0]),
                [f"DOMAIN-SUFFIX,{name}" for name in PICACG_DOMAINS],
            )
        self.assertEqual(
            body(files[Path("QuantumultX/QX_EhViewer.list")][0]),
            [f"HOST-SUFFIX,{name},EH" for name in EH_DOMAINS]
            + ["IP-CIDR,178.175.128.0/21,EH"],
        )
        self.assertEqual(
            body(files[Path("QuantumultX/QX_Picacg.list")][0]),
            [f"HOST-SUFFIX,{name},proxy" for name in PICACG_DOMAINS],
        )

    def test_unchanged_files_keep_bytes_and_mtime(self):
        self.run_update()
        before = self.snapshot()
        self.run_update(LATER)
        self.assertEqual(self.snapshot(), before)

    def test_only_changed_service_is_rewritten(self):
        self.run_update()
        before = self.snapshot()
        self.feeds[sync.PICACG_SOURCE] += "\nnew.example.com"
        self.run_update(LATER)
        for path, state in self.snapshot().items():
            if "Picacg" in path.name:
                self.assertNotEqual(state, before[path])
                self.assertIn(b"new.example.com", state[0])
            else:
                self.assertEqual(state, before[path])

    def test_bad_second_source_never_overwrites_first_service(self):
        self.run_update()
        before = self.snapshot()
        self.feeds[sync.EH_SOURCE] += "\nDOMAIN-SUFFIX,example.com"
        self.feeds[sync.PICACG_SOURCE] = "<html>Not a rule feed</html>"
        with self.assertRaisesRegex(ValueError, "domain-list-community"):
            self.run_update(LATER)
        self.assertEqual(self.snapshot(), before)

    def test_failed_download_leaves_previous_outputs(self):
        self.run_update()
        before = self.snapshot()

        def broken_fetch(url):
            if url == sync.PICACG_SOURCE:
                raise OSError("connection failed")
            return self.feeds[url] + "\nDOMAIN-SUFFIX,example.com"

        with self.assertRaisesRegex(ValueError, "connection failed"):
            self.run_update(LATER, fetch=broken_fetch)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
