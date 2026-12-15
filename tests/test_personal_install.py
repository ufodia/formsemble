"""Exercise the personal installer with generated GitHub archives and a temporary home."""

import contextlib
import importlib.util
import io
import json
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch


SOURCE = Path(__file__).resolve().parents[1] / "tools" / "install_personal.py"
SPEC = importlib.util.spec_from_file_location("install_personal", SOURCE)
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


def archive(name, sha, extra=None, profile=True):
    out = io.BytesIO()
    root = f"{name}-{sha}/"
    with zipfile.ZipFile(out, "w") as z:
        z.comment = sha.encode()
        z.writestr(root + "README.md", "never installed")
        z.writestr(root + f"skills/{name}/SKILL.md", f"---\nname: {name}\n---\n{sha}")
        z.writestr(root + f"skills/{name}/references/example.md", "evidence")
        if name == "formsemble" and profile:
            z.writestr(root + f"agents/{installer.AGENT}", f'name = "ufodia-interaction-reviewer"\n# {sha}')
        if extra:
            z.writestr(extra, "ignored")
    return out.getvalue()


class PersonalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.refs = {name: "a" * 40 for name in installer.BASELINE}
        self.skills = self.home / ".agents" / "skills"
        self.reviewer = self.home / ".codex" / "agents" / installer.AGENT

    def github(self, url, limit):
        name, _, sha = url.split("/ufodia/")[1].partition("/")
        if sha == "git/ref/heads/main":
            return json.dumps({"ref": "refs/heads/main", "object": {"sha": self.refs[name]}})
        self.assertTrue(sha.startswith("zip/"))
        return archive(name, sha[4:], profile=sha[4:] != installer.BASELINE[name])

    def execute(self, *args, raw=None):
        output = io.StringIO()
        with patch.object(Path, "home", return_value=self.home), patch.object(installer, "fetch", self.github), \
                patch("sys.stdin", io.StringIO(raw or json.dumps(self.refs))), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = installer.main(["--refs", "-", *args])
        self.log = output.getvalue()
        return result

    def test_dry_run_then_fresh_and_repeat_install(self):
        self.assertEqual(self.execute(), 0, self.log)
        self.assertFalse(list(self.home.iterdir()))
        self.assertEqual(self.execute("--apply"), 0, self.log)
        self.assertEqual({p.name for p in self.skills.iterdir()}, self.refs.keys())
        self.assertTrue(self.reviewer.is_file())
        self.assertFalse(list(self.home.rglob("README.md")))
        self.assertTrue((self.skills / "formsemble/references/example.md").is_file())
        self.assertEqual(self.execute("--apply"), 0, self.log)
        self.assertNotIn("Staging", self.log)

    def test_bad_pins_and_remote_change_prevent_writes(self):
        data = json.dumps(self.refs)
        for raw in ("{}", data.replace("a" * 40, "main"), data[:-1] + ', "formsemble":"a"}',
                    data.replace("a" * 40, "b" * 40, 1)):
            self.assertEqual(self.execute("--apply", raw=raw), 1)
            self.assertFalse(list(self.home.iterdir()))

    def test_git_mode_checks_only_exact_public_main_and_still_verifies_archives(self):
        answer = b"a" * 40 + b"\trefs/heads/main\n"
        with patch.object(installer.subprocess, "run", return_value=Mock(stdout=answer)) as git:
            self.assertEqual(self.execute("--git", "--apply"), 0, self.log)
            calls = [call.args[0] for call in git.call_args_list]
            self.assertCountEqual(calls, [
                ["git", "ls-remote", "--exit-code", "--refs",
                 f"https://github.com/ufodia/{name}.git", "refs/heads/main"] for name in self.refs
            ])
            self.assertTrue(self.reviewer.is_file())

    def test_git_verification_stops_before_writing_on_error_or_ambiguity(self):
        answer = b"a" * 40 + b"\trefs/heads/main\n"
        with patch.object(installer.subprocess, "run") as git:
            for bad in (b"", answer * 2, answer.replace(b"main", b"next"), b"b" + answer[1:]):
                git.return_value = Mock(stdout=bad)
                self.assertEqual(self.execute("--git", "--apply"), 1)
                self.assertFalse(list(self.home.iterdir()))
            git.side_effect = installer.subprocess.TimeoutExpired("git", 45)
            self.assertEqual(self.execute("--git", "--apply"), 1)
            self.assertFalse(list(self.home.iterdir()))

    def test_expected_reviewer_must_be_present(self):
        self.refs["formsemble"] = installer.BASELINE["formsemble"]
        self.assertEqual(self.execute("--apply"), 1)
        self.assertIn(installer.AGENT, self.log)
        self.assertFalse(list(self.home.iterdir()))

    def test_upgrade_retains_old_files_outside_discovery(self):
        name = "formsemble"
        old = installer.BASELINE[name]
        with patch.object(installer, "fetch", self.github):
            tree, _ = installer.package(name, old)
        self.skills.mkdir(parents=True)
        installer.stage(self.skills / name, tree)
        self.assertEqual(self.execute("--apply"), 0, self.log)
        backup, = self.home.glob(".ufodia-install-*/old-formsemble")
        self.assertTrue(installer.matches(backup, tree))
        self.assertIn(self.refs[name], (self.skills / "formsemble/SKILL.md").read_text())
        previous = self.home / "previous.json"
        previous.write_text(json.dumps(self.refs))
        self.refs[name] = "b" * 40
        self.assertEqual(self.execute("--previous", str(previous), "--apply"), 0, self.log)
        self.assertIn(self.refs[name], self.reviewer.read_text())

    def test_custom_skill_or_reviewer_blocks_entire_install(self):
        self.reviewer.parent.mkdir(parents=True)
        self.reviewer.write_text("personal reviewer")
        self.assertEqual(self.execute("--apply"), 1)
        self.assertEqual(self.reviewer.read_text(), "personal reviewer")
        self.assertFalse(self.skills.exists())
        self.reviewer.unlink()
        custom = self.skills / "decision-recheck" / "custom"
        custom.parent.mkdir(parents=True)
        custom.write_text("personal file")
        self.assertEqual(self.execute("--apply"), 1)
        self.assertEqual(custom.read_text(), "personal file")
        self.assertFalse((self.skills / "formsemble").exists())

    def test_unsafe_archives_are_refused(self):
        name, sha = "formsemble", self.refs["formsemble"]
        base = f"{name}-{sha}/skills/{name}/"
        link = zipfile.ZipInfo(base + "link")
        link.external_attr = (stat.S_IFLNK | 0o755) << 16
        for extra in (base + "../other", base + "skill.md", base + "x+y", base + "a:b",
                      base + "CON", "/absolute", "another-root/file", link):
            # Windows normalizes backslashes when writing archives. Insert one on the wire.
            data = archive(name, sha, extra).replace(b"x+y", b"x\\y")
            with self.subTest(extra=extra), patch.object(installer, "fetch", return_value=data):
                with self.assertRaises(ValueError):
                    installer.package(name, sha)
        with patch.object(installer, "fetch", return_value=archive(name, sha)):
            with self.assertRaises(ValueError):
                installer.package(name, "b" * 40)
            with patch.object(installer, "MIB", 1), self.assertRaises(ValueError):
                installer.package(name, sha)

    def test_linked_destination_refused(self):
        other = self.home / "other"
        other.mkdir()
        try:
            (self.home / ".agents").symlink_to(other, target_is_directory=True)
        except (OSError, NotImplementedError):
            # Standard Windows accounts might not have permission to create a link.
            info = Mock(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            with patch.object(Path, "lstat", return_value=info), self.assertRaises(ValueError):
                installer.check_parents(self.skills / "formsemble")
            return
        self.assertEqual(self.execute("--apply"), 1)
        self.assertFalse(list(other.iterdir()))

    def test_interrupted_update_restores_both_previous_versions(self):
        a = self.skills / "formsemble"
        self.skills.mkdir(parents=True)
        self.reviewer.parent.mkdir(parents=True)
        original = {"SKILL.md": b"old"}
        installer.stage(a, original)
        self.reviewer.write_bytes(b"before")
        changes = [(a, original, {"SKILL.md": b"new"}), (self.reviewer, b"before", b"after")]
        with patch.object(installer.os, "link", side_effect=OSError("interrupted")), \
                contextlib.redirect_stdout(io.StringIO()), self.assertRaises(OSError):
            installer.install(self.home, changes)
        self.assertTrue(installer.matches(a, original))
        self.assertEqual(self.reviewer.read_bytes(), b"before")
