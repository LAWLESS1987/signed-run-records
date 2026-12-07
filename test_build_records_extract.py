"""build_records_extract.py must refuse before writing anything, and must not echo what it refused.

Run: python -I test_build_records_extract.py -v   (needs git on PATH; -I leaves the current folder off sys.path,
so -m unittest cannot import this file)

The script reads a git repository laid out like the private record, so each test makes a small throwaway one in a
temporary folder, copies the script into it, and runs it there. Nothing here reads or writes this repository.
"""
import os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.environ.get("EXTRACT_SCRIPT", os.path.join(HERE, "build_records_extract.py"))
BASE = "reviews/signed-run-packet-2026-11-17/"
# Synthetic markers: each sits next to (or inside) a forbidden pattern, inside the 20/5-character window the
# unfixed error printed. None is a real link or address.
MARKER_A = "QQSYNTHETICMARKERAQQ"
MARKER_B = "zzsyntheticmarkerbzz"
FORBIDDEN = "note %s https://chatgpt.com/c/%s end\n" % (MARKER_A, MARKER_B)


def _git(repo, *a):
    subprocess.run(["git", "-C", repo, "-c", "user.name=test", "-c", "user.email=test@users.noreply.github.com",
                    "-c", "commit.gpgsign=false"] + list(a), check=True, capture_output=True)


class RefuseBeforeWrite(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="extract_test_")
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, BASE, "runs", "r1"))
        with open(os.path.join(self.repo, BASE, "runs", "r1", "a_clean.txt"), "w", newline="\n") as fh:
            fh.write("a clean record\n")
        with open(os.path.join(self.repo, BASE, "runs", "r1", "b_forbidden.txt"), "w", newline="\n") as fh:
            fh.write(FORBIDDEN)
        shutil.copy(SCRIPT, os.path.join(self.repo, "build_records_extract.py"))
        _git(self.repo, "init", "-q")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "fixture")
        self.out = os.path.join(self.tmp, "out")

    def tearDown(self):
        def writable(func, path, _exc):  # git writes its objects read-only; Windows will not remove those
            os.chmod(path, 0o700)
            func(path)
        shutil.rmtree(self.tmp, onerror=writable)

    def _run(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(self.repo, "build_records_extract.py"), self.out],
                           capture_output=True, text=True)
        said = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, "the build must refuse: " + said)
        self.assertIn("runs/r1/b_forbidden.txt", said, "the refusal should name the file")
        return said

    def test_forbidden_content_writes_nothing(self):
        self._run()
        self.assertFalse(os.path.exists(self.out), "nothing may be written when a check fails; found: %r"
                         % ([os.path.relpath(os.path.join(d, f), self.out) for d, _, fs in os.walk(self.out)
                             for f in fs][:5],))

    def test_refusal_does_not_echo_forbidden_content(self):
        said = self._run()
        for marker in (MARKER_A, MARKER_B, "chatgpt.com"):
            self.assertNotIn(marker, said, "the refusal echoed the forbidden content")


class CleanAndScriptCopy(unittest.TestCase):
    """A clean record set must build; a leak in the script copy must be reported by file and rule number only.

    Codex's input: a clean runs/clean.txt reached the script-copy check and failed, because the public (redacted)
    script matched its own placeholder literals, and the message printed the regex.
    """
    def _repo(self, extra_script_line=""):
        self.tmp = tempfile.mkdtemp(prefix="extract_test_")
        repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(repo, BASE, "runs"))
        with open(os.path.join(repo, BASE, "runs", "clean.txt"), "w", newline="\n") as fh:
            fh.write("a clean record\n")
        with open(SCRIPT, encoding="utf-8") as fh:
            src = fh.read()
        with open(os.path.join(repo, "build_records_extract.py"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(src + extra_script_line)
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
        self.out = os.path.join(self.tmp, "out")
        r = subprocess.run([sys.executable, "-I", os.path.join(repo, "build_records_extract.py"), self.out],
                           capture_output=True, text=True)
        return r, r.stdout + r.stderr

    def tearDown(self):
        def writable(func, path, _exc):
            os.chmod(path, 0o700)
            func(path)
        shutil.rmtree(self.tmp, onerror=writable)

    def test_clean_records_build(self):
        r, said = self._repo()
        self.assertEqual(r.returncode, 0, "a clean set must build: " + said)
        for name in ("runs/clean.txt", "SANITIZED.json", "README.md", "build_records_extract.py"):
            self.assertTrue(os.path.isfile(os.path.join(self.out, name)), name + " not written")

    def test_script_copy_leak_named_by_file_and_rule(self):
        # rule 5 (chat links); the marker sits beside it so an echo of the match or its pattern would show
        r, said = self._repo("# %s https://chatgpt.com/c/%s\n" % (MARKER_A, MARKER_B))
        self.assertNotEqual(r.returncode, 0, "the build must refuse: " + said)
        self.assertFalse(os.path.exists(self.out), "nothing may be written when a check fails")
        self.assertIn("build_records_extract.py: rule 5", said)
        for leak in (MARKER_A, MARKER_B, "chatgpt", "(?i)", "\\b"):
            self.assertNotIn(leak, said, "the refusal echoed a match or a pattern")


if __name__ == "__main__":
    unittest.main()
