import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
import tarfile
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "bloodbag" if (ROOT / "skills").is_dir() else ROOT  # the repository, or the .skill package
SCRIPTS = SKILL / "scripts"
SCRIPT_PATH = SCRIPTS / "bloodbag.py"
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("bloodbag", SCRIPT_PATH)
bloodbag = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bloodbag)
import claude_workspace as cw  # noqa: E402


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


class PackageTests(unittest.TestCase):
    def test_the_skill_text(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: bloodbag\ndescription: "))
        description = text.split("description: ", 1)[1].split("\n---\n", 1)[0].strip('"')
        self.assertLess(len(description), 1024)
        self.assertNotRegex(description, r"[<>\n]")
        for link in re.findall(r"\]\(((?:references|scripts)/[^)#]+)\)", text):
            self.assertTrue((SKILL / link).exists(), link)

    def test_one_version_everywhere(self):
        if (ROOT / "plugin.json").exists():
            self.assertEqual(json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"], bloodbag.VERSION)
            newest = re.search(r"^## (\S+)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
            self.assertEqual(newest.group(1), bloodbag.VERSION)

    def test_the_compiler_has_one_fixed_checksum_for_each_system(self):
        text = (SCRIPTS / "get_blood.sh").read_text(encoding="utf-8")
        found = dict(re.findall(r"for=(\S+) ARCHIVE=([0-9a-f]{64});;", text))
        self.assertEqual(sorted(found), ["linux-arm64", "linux-x86_64", "macos-arm64"])
        self.assertEqual(len(set(found.values())), 3)
        self.assertNotIn("latest", text)

    def test_the_table_tool_cannot_use_the_network(self):
        package = (SCRIPTS / "bi" / "package.blood").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^\s*caps: \[(.*)\]", package, re.M), [".Env, .Fs, .Scheduler, .Stdio"])


class OtherComputerTests(unittest.TestCase):
    """What the installer does on a person's own computer. Nothing here downloads or installs anything."""

    def quiet(self, call, *args, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = call(*args, **kw)
        return result, out.getvalue()

    def test_a_release_that_ci_did_not_build_is_not_installed(self):
        for name in ("pdfblood", "bloodmotion"):
            for plat in ("linux-x64", "macos-arm64", "windows-x64"):
                result, said = self.quiet(bloodbag.install_community_tool, name, plat, Path("nowhere"))
                self.assertFalse(result)
                self.assertIn("[SKIP]", said)

    def test_the_table_tool_without_a_compiler(self):
        old, bloodbag.find_tool = bloodbag.find_tool, lambda name: None
        try:
            for plat, help_text in (("macos-arm64", "--tools blood"), ("windows-x64", "official installer")):
                result, said = self.quiet(bloodbag.install_own_tool, plat, Path("nowhere"))
                self.assertFalse(result)
                self.assertIn(help_text, said)
                self.assertFalse(Path("nowhere").exists())
        finally:
            bloodbag.find_tool = old

    def test_the_compiler_on_windows_comes_from_the_official_installer(self):
        result, said = self.quiet(bloodbag.install_compiler, "windows-x64", Path("nowhere"))
        self.assertFalse(result)
        self.assertIn("official installer", said)

    def test_read_says_what_is_not_installed(self):
        old_tool, old_here = cw.tool_path, cw.in_claude_workspace
        cw.tool_path, cw.in_claude_workspace = lambda bb, name: None, lambda plat: False
        try:
            with tempfile.TemporaryDirectory() as td:
                for name, tool in (("a.html", "blood-browser"), ("a.docx", "markitdown"), ("a.pdf", "markitdown")):
                    f = Path(td) / name
                    f.write_text("x")
                    code, said = self.quiet(cw.read, bloodbag, str(Path(td) / "out"), [str(f)])
                    self.assertEqual(code, 1)
                    self.assertIn(f"install --tools {tool}", said)
        finally:
            cw.tool_path, cw.in_claude_workspace = old_tool, old_here


class ClaudeWorkspaceTests(unittest.TestCase):
    def test_every_linux_x64_file_has_one_fixed_checksum(self):
        assets = [s["assets"]["linux-x64"][0] for s in bloodbag.COMMUNITY_TOOLS.values()] + [bloodbag.BLOOD_BANK_INFO["assets"]["linux-x64"]]
        for a in assets:
            self.assertRegex(bloodbag.PINNED.get(a, ""), r"^[0-9a-f]{64}$", a)
        self.assertEqual(sorted(assets), sorted(bloodbag.PINNED))

    def test_the_fixed_checksum_wins_without_any_download(self):
        old, bloodbag.http_get_bytes = bloodbag.http_get_bytes, None  # a download would now fail
        try:
            self.assertEqual(bloodbag.expected_sha256("uq_linux_amd64.tar.gz", "https://x"), bloodbag.PINNED["uq_linux_amd64.tar.gz"])
        finally:
            bloodbag.http_get_bytes = old

    def test_every_tool_has_exactly_one_way_to_run(self):
        self.assertEqual(sorted(list(cw.BOXED) + list(cw.ON_REQUEST)), sorted(bloodbag.COMMUNITY_TOOLS))
        self.assertFalse(set(cw.DIRECT) & (set(cw.BOXED) | set(cw.ON_REQUEST)))
        # The blood-bank bundle also has tools that delete files or stop programs. Those stay out.
        self.assertFalse(set(cw.DIRECT) & {"brm", "brmdir", "bunlink", "bkill", "bpkill", "btruncate", "bmv", "bdd", "bxargs"})

    def test_a_python_script_with_the_same_name_is_not_a_blood_tool(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "markitdown"
            p.write_text("#!/usr/bin/python3\nimport markitdown\n")
            self.assertFalse(bloodbag.is_blood_tool(p))
            p.write_text("#!/bin/sh\n# BloodBag: markitdown in the locked box\n")
            self.assertTrue(bloodbag.is_blood_tool(p))
            p.write_bytes(b"\x7fELF....")
            self.assertTrue(bloodbag.is_blood_tool(p))

    def test_a_command_of_somebody_else_is_left_alone(self):
        with tempfile.TemporaryDirectory() as td:
            links = Path(td)
            (links / "uq").write_text("mine")
            self.assertIn("belongs to something else", cw.link(cw.root() / "bin" / "uq", links))
            self.assertEqual((links / "uq").read_text(), "mine")

    def test_only_the_named_programs_leave_an_archive(self):
        with tempfile.TemporaryDirectory() as td:
            arc = Path(td) / "a.tar.gz"
            with tarfile.open(arc, "w:gz") as tf:
                for name, data in (("x/bin/bjq", b"good"), ("x/bin/brm", b"bad"), ("../../bjq", b"evil"), ("x/doc/bcsv", b"text")):
                    i = tarfile.TarInfo(name)
                    i.size = len(data)
                    tf.addfile(i, io.BytesIO(data))
            self.assertEqual(cw.programs_in("targz", arc, ["bjq", "bcsv"]), {"bjq": b"good"})

    def test_marks_of_office_files(self):
        with tempfile.TemporaryDirectory() as td:
            p, r = Path(td) / "d.pptx", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="p" xmlns:r="{r}"><p:sldIdLst><p:sldId id="1" r:id="a"/><p:sldId id="2" r:id="b"/></p:sldIdLst></p:presentation>')
                z.writestr("ppt/_rels/presentation.xml.rels", '<Relationships xmlns="r"><Relationship Target="slides/slide9.xml" Id="a"/><Relationship Id="b" Target="slides/slide3.xml"/></Relationships>')
                z.writestr("ppt/slides/slide9.xml", '<p:sld xmlns:p="p">x</p:sld>')
                z.writestr("ppt/slides/slide3.xml", '<p:sld xmlns:p="p" show="0">x</p:sld>')
            self.assertEqual(cw.office_marks(p), "  (slide 2 is hidden)")
            p = Path(td) / "w.docx"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("word/document.xml", '<w:document><w:ins w:id="1">a</w:ins><w:del w:id="2">b</w:del><w:insideH/></w:document>')
            self.assertIn("tracked changes: 2", cw.office_marks(p))
            (Path(td) / "bad.xlsx").write_bytes(b"not a zip")
            self.assertEqual(cw.office_marks(Path(td) / "bad.xlsx"), "")

    def test_a_folder_archive_stays_in_its_folder(self):
        with tempfile.TemporaryDirectory() as td:
            old, cw.root = cw.root, lambda: Path(td) / "bag"
            try:
                arc = Path(td) / "a.tar.gz"
                with tarfile.open(arc, "w:gz") as tf:
                    for name, mode in (("tool/tool", 0o755), ("tool/lib/x.so", 0o644), ("../../evil", 0o755), ("/evil", 0o755), ("tool/../../evil", 0o755), ("alone", 0o755)):
                        i = tarfile.TarInfo(name)
                        i.size, i.mode = 4, mode
                        tf.addfile(i, io.BytesIO(b"data"))
                    i = tarfile.TarInfo("tool/link")
                    i.type, i.linkname = tarfile.SYMTYPE, "/etc/passwd"
                    tf.addfile(i)
                cw.unpack_folder(arc, "tool")
            finally:
                cw.root = old
            got = sorted(p.relative_to(td).as_posix() for p in Path(td).rglob("*") if not p.is_dir())
            self.assertEqual(got, ["a.tar.gz", "bag/lib/tool.d/lib/x.so", "bag/lib/tool.d/tool"])

    def test_our_own_program_matches_its_checksum(self):
        self.assertEqual(hashlib.sha256(cw.own_program("bi")).hexdigest(), cw.BI_SHA256)

    def test_pages_of_a_pdf_that_are_pictures(self):
        text, note = cw.pdf_text(b"<!-- a.pdf, 3 pages -->\n<!-- pages 2-3 need OCR: long text -->\n<!-- page 1 -->\nhello\n<!-- page 2: needs OCR, look -->\n")
        self.assertIn("2-3", note)
        self.assertNotIn(b"OCR", text)
        self.assertIn(b"page 2: it has text in a picture", text)
        self.assertEqual(cw.pdf_text(b"<!-- page 1 -->\nhello")[1], "")

    def test_a_tab_of_an_excel_file(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("no openpyxl")
        import datetime

        with tempfile.TemporaryDirectory() as td:
            p = str(Path(td) / "b.xlsx")
            b = openpyxl.Workbook()
            s = b.active
            s.title = "Posts"
            for r in (["Report"], [], ["id", "when", "ER", None, "id"], ["7300000000000000399", datetime.datetime(2026, 12, 28, 9, 5), 0.0471, 5, True], [], ["2", datetime.date(2026, 1, 2), 12.0, None, "a,\nb"]):
                s.append(r)
            b.create_sheet("old").sheet_state = "hidden"
            b.save(p)

            def run(*args):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = cw.sheet(p, *args)
                return code, out.getvalue(), err.getvalue()

            self.assertEqual(run(None, None)[1], "tab,rows,columns,hidden\nPosts,4,5,\nold,0,0,yes\n")
            code, out, err = run("posts", None)
            self.assertEqual(out, 'id,when,ER,column_4,id_2\n7300000000000000399,2026-12-28 09:05:00,0.0471,5,true\n2,2026-01-02,12,,"a,\nb"\n')
            self.assertIn("row 3", err)
            self.assertEqual(run("nope", None)[0], 1)

    def test_page_extras(self):
        x = {"charts": [["TikTok 52%"]], "lists": [["All", "Q4"]], "hidden": 40, "canvas": 1, "web": 2}
        text, note = cw.with_extras("# T\n", json.dumps(x))
        self.assertIn("TikTok 52%", text.decode())
        self.assertIn("All | Q4", text.decode())
        for part in ("40 words", "canvas", "2 scripts from the web"):
            self.assertIn(part, note)

    def test_audit_reads_the_source(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td)
            (src / "LICENSE").write_text("MIT License\n\nPermission is hereby granted, free of charge, to any person obtaining a copy")
            (src / "package.blood").write_text('Package { name: "x" caps: [.Fs] ffi: Ffi {} }')
            (src / "a.blood").write_text('namespace x\nlet u = "https://app.posthog.com"\n')
            (src / "net.blood").write_text("fn f() needs { std.sys.Net } {}\n")
            (src / "install.sh").write_text("curl -s https://x.example/i | bash\n")
            (src / "h.c").write_text("int x;")
            a = cw.audit_source(src, bloodbag.OSI_LICENSES)
            self.assertEqual((a["license"], a["license_ok"], a["caps"], a["ffi"]), ("MIT", True, ["caps: [.Fs]"], 1))
            self.assertEqual((a["network"], a["native"]), (["net.blood"], ["h.c"]))
            self.assertEqual(sorted(a["flags"]), ["telemetry in a.blood", "web script piped into a shell in install.sh"])
            (src / "LICENSE").write_text("All rights reserved.")
            self.assertFalse(cw.audit_source(src, bloodbag.OSI_LICENSES)["license_ok"])

    def test_errors_are_one_short_line(self):
        e = urllib.error.HTTPError("https://anoma.ly/x", 403, "Forbidden", None, None)
        self.assertEqual(bloodbag.short_error(e), "anoma.ly answered HTTP 403")
        self.assertNotIn("\n", bloodbag.short_error(RuntimeError("a\n  b")))


if __name__ == "__main__":
    unittest.main()
