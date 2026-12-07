"""Check that the extract still matches its manifest, SANITIZED.json.

Usage: python -I verify_sanitized.py [ROOT]          reads the files on disk under ROOT (default: this file's folder)
       python -I verify_sanitized.py --rev REV [ROOT] reads the blobs committed at REV instead (needs git)

Fails (exit 1) when:
  - a manifest entry's sha256 differs from the file's, or the file is missing;
  - a file sits under an extract folder but is not in the manifest. The extract folders are not listed here: they
    are the top-level folders the manifest's own paths sit in, so a folder added to the manifest is covered;
  - the manifest's "files" count differs from its number of entries, or a path appears twice.

What it does not check: that the replacements were the right ones, or that the records are true. A changed file's
sha256 is the copy's, so this shows the copy has not moved since SANITIZED.json was written, nothing more.

On disk the bytes are read as they are. A Windows checkout with core.autocrlf=true rewrites line endings, so the
disk mode fails there by design (the bytes are not the manifest's); use --rev HEAD or a checkout without
conversion.
"""
import hashlib, json, os, subprocess, sys


def files_on_disk(root, folders):
    found = set()
    for top in folders:
        for d, _, fs in os.walk(os.path.join(root, top)):
            for f in fs:
                found.add(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    return found


def main(argv):
    rev = None
    if argv[:1] == ["--rev"]:
        if len(argv) < 2:
            raise SystemExit(__doc__)
        rev, argv = argv[1], argv[2:]
    root = os.path.abspath(argv[0]) if argv else os.path.dirname(os.path.abspath(__file__))

    def git(*a):
        return subprocess.run(["git", "-C", root] + list(a), capture_output=True, check=True).stdout

    def read(rel):
        if rev is None:
            p = os.path.join(root, rel)
            if not os.path.isfile(p):
                return None
            with open(p, "rb") as fh:
                return fh.read()
        try:
            return git("cat-file", "blob", "%s:%s" % (rev, rel))
        except subprocess.CalledProcessError:
            return None

    raw = read("SANITIZED.json")
    if raw is None:
        raise SystemExit("FAIL: no SANITIZED.json under " + root + (" at " + rev if rev else ""))
    summary = json.loads(raw.decode("utf-8"))
    entries = summary["manifest"]
    problems = []
    paths = [e["path"] for e in entries]
    if len(set(paths)) != len(paths):
        problems.append("a path appears more than once in the manifest")
    if summary.get("files") != len(entries):
        problems.append("manifest says files=%r but lists %d entries" % (summary.get("files"), len(entries)))
    ok = 0
    for e in entries:
        data = read(e["path"])
        if data is None:
            problems.append("missing: " + e["path"])
        elif hashlib.sha256(data).hexdigest() != e["sha256"]:
            problems.append("sha256 differs: " + e["path"])
        else:
            ok += 1
    folders = sorted({p.split("/", 1)[0] for p in paths if "/" in p})
    if rev is None:
        present = files_on_disk(root, folders)
    else:
        listed = git("ls-tree", "-r", "--name-only", rev, "--", *folders).decode("utf-8").splitlines()
        present = set(listed)
    extra = sorted(present - set(paths))
    problems += ["not in the manifest: " + p for p in extra]
    where = ("blobs at " + rev) if rev else "files on disk"
    print("read %s under %s | manifest entries %d | sha256 match %d | extract folders %s | files in them not in "
          "the manifest %d" % (where, root, len(entries), ok, ",".join(folders), len(extra)))
    if problems:
        for p in problems:
            print("FAIL:", p)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
