#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deep self-test: prove the byte pipeline still reproduces the shipped base.

`preflight.py` proves the package files were not tampered with.  This script
proves something stronger: that the toolchain still turns a known input into
the known bytes.  It is a regression test, not a correctness proof -- it says
"nothing changed", not "everything is right".

    python scripts/selftest.py

What it does (nothing outside a temp dir is written):

  1. invert patch/setup_v15.json and apply it to recovery/NEC8_79A_cleanbase_v6.bin
     -> a 0/47 "stock" image (the known input);
  2. run the real `bioskit.py patch` on it;
  3. assert the output is BYTE-IDENTICAL to the shipped base (same SHA256,
     the value already listed in SHA256SUMS.txt -- no extra golden constant);
  4. assert `plan` reads the intermediate as 0/47 and the result as 47/47,
     and that a second `patch` is a no-op that writes no file;
  5. assert the 47-entry table splits 8 visibility bytes / 19 16-bit operands
     / 1 single byte.

Takes ~10 s and ~100 MB of RAM (two 16 MiB images plus a 17 MB decompressed
volume).  Run it after any change to tools/ or scripts/.  Exit 0 = pipeline is
unchanged; non-zero = stop and report -- do NOT "fix" it by editing hashes.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "recovery", "NEC8_79A_cleanbase_v6.bin")
TABLE = os.path.join(ROOT, "patch", "setup_v15.json")
BUILD = os.path.join(ROOT, "tools", "build_image.py")
BIOSKIT = os.path.join(ROOT, "scripts", "bioskit.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")

checks = []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=ENV)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def make_workdir():
    """A writable scratch dir: env override, system temp, package parent, cwd.

    Deliberately NOT tempfile.mkdtemp(): it creates the directory with mode
    0o700, and under some sandboxes (including DSH on Windows) such a directory
    is not writable by the very process that created it.  os.mkdir() with the
    default mode is, and each candidate is probed before use.
    """
    candidates = [os.environ.get("NEC8_SELFTEST_TMP"), tempfile.gettempdir(),
                  os.path.dirname(ROOT), os.getcwd()]
    tag = os.urandom(3).hex()
    for parent in candidates:
        if not parent or not os.path.isdir(parent):
            continue
        d = os.path.join(parent, "nec8-selftest-%d-%s" % (os.getpid(), tag))
        try:
            os.mkdir(d)
        except OSError:
            continue
        try:
            probe = os.path.join(d, ".probe")
            with open(probe, "wb") as f:
                f.write(b"")
            os.remove(probe)
            return d
        except OSError:
            try:
                os.rmdir(d)
            except OSError:
                pass
            continue
    return None


def table_shape(edits):
    """(visibility bytes, complete 16-bit operands, unpaired trailing bytes)."""
    vis = [e for e in edits if e[1] in (0x12, 0x46) and e[2] in (0x46, 0x47)]
    rest = [e for e in edits if e not in vis]
    runs, cur = [], []
    for e in rest:
        if cur and e[0] == cur[-1][0] + 1:
            cur.append(e)
        else:
            if cur:
                runs.append(cur)
            cur = [e]
    if cur:
        runs.append(cur)
    pairs = sum(len(r) // 2 for r in runs)
    singles = sum(len(r) % 2 for r in runs)
    return len(vis), pairs, singles


def main():
    print("root:", ROOT)
    print("base:", os.path.relpath(BASE, ROOT), sha(BASE))
    if not os.path.isfile(BASE):
        print("! recovery base missing; cannot self-test")
        return 1

    tmp = make_workdir()
    if not tmp:
        print("! no writable scratch directory; cannot self-test (this is an "
              "environment problem, not a pipeline failure)")
        return 2
    try:
        edits = json.load(open(TABLE, encoding="utf-8"))["edits"]
        inv_path = os.path.join(tmp, "inverse.json")
        inv = [[off, new, old] for off, old, new in edits]
        json.dump({"edits": inv}, open(inv_path, "w", encoding="utf-8"))
        ck("patch table is 47 entries", len(edits) == 47, str(len(edits)))
        vis, pairs, singles = table_shape(edits)
        ck("table splits 8 / 19 pairs / 1 single", (vis, pairs, singles) == (8, 19, 1),
           "got %d / %d pairs / %d singles" % (vis, pairs, singles))

        stock = os.path.join(tmp, "stock.bin")
        rc, out = run([BUILD, BASE, stock, "--setup-json", inv_path])
        ck("rebuild stock from base", rc == 0 and os.path.getsize(stock) == 0x1000000,
           "rc=%d %s" % (rc, out.strip().splitlines()[-1] if out.strip() else ""))

        rc, out = run([BIOSKIT, "plan", stock])
        ck("plan(stock) reads 0/47",
           rc == 0 and "0/47 applied (stock)" in out,
           [l for l in out.splitlines() if "patch state" in l][:1])

        patched = os.path.join(tmp, "patched.bin")
        rc, out = run([BIOSKIT, "patch", stock, patched])
        ck("patch(stock) reports 47 diffs",
           rc == 0 and "volume diffs : 47 (expected 47)" in out, "rc=%d" % rc)
        ck("patch(stock) is byte-identical to the shipped base",
           os.path.isfile(patched) and sha(patched) == sha(BASE),
           sha(patched) if os.path.isfile(patched) else "no output")

        rc, out = run([BIOSKIT, "plan", patched])
        ck("plan(patched) reads 47/47",
           rc == 0 and "47/47 applied (patched)" in out,
           [l for l in out.splitlines() if "patch state" in l][:1])

        again = os.path.join(tmp, "again.bin")
        rc, out = run([BIOSKIT, "patch", patched, again])
        ck("second patch is a no-op",
           rc == 0 and "already patched" in out and not os.path.exists(again),
           "rc=%d file=%s" % (rc, os.path.exists(again)))
    except Exception as exc:                                   # noqa: BLE001
        ck("selftest ran", False, repr(exc))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    failed = 0
    for name, ok, detail in checks:
        print("  %-52s %s %s" % (name, "PASS" if ok else "FAIL", "" if ok else detail))
        failed += 0 if ok else 1
    print("\n%d checks, %d failed" % (len(checks), failed))
    if failed:
        print("\n! SELFTEST FAILED - the byte pipeline changed. Do not re-baseline the "
              "hashes; find out what moved first, or bump the version and say so.")
        return 1
    print("\nSELFTEST OK - the 47-edit pipeline still reproduces the shipped base.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
