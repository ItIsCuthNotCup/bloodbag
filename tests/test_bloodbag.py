import hashlib
import importlib.util
import io
import os
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "skills" / "bloodbag" / "scripts" / "bloodbag.py"
SPEC = importlib.util.spec_from_file_location("bloodbag", SCRIPT_PATH)
bloodbag = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bloodbag)


class BloodBagSafetyTests(unittest.TestCase):
    def test_url_allowlist_blocks_http_and_untrusted_hosts(self):
        bloodbag._assert_safe_url("https://anoma.ly/release/bgrep/cli/stable.json")
        bloodbag._assert_safe_url("https://blood.so/api/v1/projects.json")
        bloodbag._assert_safe_url("https://github.com/context-dot-dev/blood-browser/releases")
        with self.assertRaises(ValueError):
            bloodbag._assert_safe_url("http://anoma.ly/release/bgrep/cli/stable.json")
        with self.assertRaises(ValueError):
            bloodbag._assert_safe_url("https://evil.example.com/payload.exe")

    def test_parse_checksum_file_formats(self):
        h1 = "a" * 64
        h2 = "b" * 64
        sample = f"{h1}  tool-v1-linux-x64.tar.gz\n{h2} *dir/tool-v1-win-x64.zip\n"
        self.assertEqual(bloodbag.parse_checksum_file(sample, "tool-v1-linux-x64.tar.gz"), h1)
        self.assertEqual(bloodbag.parse_checksum_file(sample, "tool-v1-win-x64.zip"), h2)
        self.assertIsNone(bloodbag.parse_checksum_file(sample, "missing.zip"))

    def test_verify_sha256_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "sample.bin"
            data = b"bloodbag-verified-payload"
            f.write_bytes(data)
            good = hashlib.sha256(data).hexdigest()
            bloodbag.verify_sha256(f, good, "sample.bin")
            with self.assertRaises(RuntimeError):
                bloodbag.verify_sha256(f, "0" * 64, "sample.bin")

    def test_zip_slip_blocked(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            evil_zip = tdp / "evil.zip"
            with zipfile.ZipFile(evil_zip, "w") as zf:
                zf.writestr("../../escaped.txt", "pwned")
            out = tdp / "extract"
            out.mkdir()
            with self.assertRaises(RuntimeError):
                bloodbag.safe_extract_zip(evil_zip, out)

    def test_configure_idempotent_upsert_and_remove(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "AGENTS.md"
            target.write_text("# Existing Project Rules\nKeep tests green.\n", encoding="utf-8")
            bloodbag.upsert_marked_block(target, bloodbag.ROUTING_BLOCK)
            txt1 = target.read_text(encoding="utf-8")
            self.assertIn("# Existing Project Rules", txt1)
            self.assertIn(bloodbag.ROUTING_START, txt1)
            # Second call must not duplicate
            bloodbag.upsert_marked_block(target, bloodbag.ROUTING_BLOCK)
            txt2 = target.read_text(encoding="utf-8")
            self.assertEqual(txt1.count(bloodbag.ROUTING_START), 1)
            self.assertEqual(txt1, txt2)
            # Remove must restore cleanly
            bloodbag.upsert_marked_block(target, bloodbag.ROUTING_BLOCK, remove=True)
            txt3 = target.read_text(encoding="utf-8")
            self.assertNotIn(bloodbag.ROUTING_START, txt3)
            self.assertIn("# Existing Project Rules", txt3)

    def test_all_curated_tools_have_osi_licenses(self):
        for name, spec in bloodbag.COMMUNITY_TOOLS.items():
            self.assertIn(spec["license"], bloodbag.OSI_LICENSES, f"{name} license not OSI")


if __name__ == "__main__":
    unittest.main()
