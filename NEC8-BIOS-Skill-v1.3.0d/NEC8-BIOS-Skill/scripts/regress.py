#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI gate regression: `plan` must refuse a non-79A image (exit 2),
a 79A image whose Setup volume cannot be read must exit 2 with
"not evaluated" (never exit 0 with a partial patch state), and
`identity --sku` must refuse a SKU slot that actually carries a
(possibly truncated) serial, and `plan` must print the OEM hint for a NEC
sample while not doing so for a markerless variant.  A second `patch --lang`
on a 47/47 image must fail instead of silently doing nothing.

Why this file exists: v1.0.4 added "plan must not silently skip patch state",
and a bad edit moved `sys.exit(2)` inside the `--inspect` branch in v1.0.19.
`selftest.py` never calls the CLI, so it could not catch that.

    python scripts/regress.py

No package file is written; everything happens in a scratch dir.
Exit 0 = gates behave; non-zero = stop and report, do NOT edit hashes.
"""
import hashlib
import os
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "recovery", "NEC8_79A_cleanbase_v6.bin")
BIOSKIT = os.path.join(ROOT, "scripts", "bioskit.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")

checks = []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))


def run(args):
    p = subprocess.run([sys.executable, BIOSKIT] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=ENV)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def make_workdir():
    """Same workaround as selftest.py: os.mkdir, not tempfile.mkdtemp (0700 breaks some sandboxes)."""
    candidates = [os.environ.get("NEC8_REGRESS_TMP"), tempfile.gettempdir(),
                  os.path.dirname(ROOT), os.getcwd()]
    tag = os.urandom(3).hex()
    for parent in candidates:
        if not parent or not os.path.isdir(parent):
            continue
        d = os.path.join(parent, "nec8-regress-%d-%s" % (os.getpid(), tag))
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


def make_variant(path, old, new):
    data = open(BASE, "rb").read()
    if old not in data:
        return None
    data = data.replace(old, new)
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_truncated_sku_fixture(path):
    """Set every DmiVar0100010700 slot to a 9-char prefix of the base serial."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    recs = kitlib.records(data)
    serials = [kitlib._text(data[d:d + l]) for p, n, d, l, s in recs
               if n in kitlib.SERIAL_NAMES]
    if not serials:
        return None
    prefix = serials[0][:9]
    if len(prefix) < 8:
        return None
    for p, n, d, l, s in recs:
        if n in kitlib.SKU_NAMES:
            if l < len(prefix):
                return None
            data[d:d + l] = prefix + b"\x00" * (l - len(prefix))
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_no_marker_fixture(path):
    """Base copy with PC-M/MATE identity markers removed (OEM-hint test)."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    for p, n, d, l, s in kitlib.records(data):
        val = kitlib._text(data[d:d + l])
        if n in kitlib.MODEL_NAMES or n in kitlib.SERIAL_NAMES:
            if val.upper().startswith(b"PC-M"):
                data[d:d + 2] = b"LX"
        elif n in kitlib.FAMILY_NAMES:
            if val.upper() == b"MATE":
                data[d:d + 4] = b"NXTE"
    with open(path, "wb") as f:
        f.write(data)
    return path


def main():
    work = make_workdir()
    if not work:
        print("REGRESS FAILED - no writable scratch dir")
        return 2
    try:
        # 1) 79A baseline: plan must evaluate the table
        code, out = run(["plan", BASE])
        ck("79A: plan exit 0", code == 0, "exit=%s" % code)
        ck("79A: patch state printed", "patch state: 47/47" in out)
        ck("79A NEC sample: OEM hint printed",
           "OEM hint" in out and "possibly NEC" in out
           and "references/MODELS.md" in out)

        fnm = make_no_marker_fixture(os.path.join(work, "no_nec_marker.bin"))
        code, out = run(["plan", fnm])
        ck("no-marker variant: no NEC hint",
           code == 0 and "no NEC marker" in out, "exit=%s" % code)

        # 1b) already-patched image + language request must fail, not silently no-op
        outl = os.path.join(work, "already_patched_lang_should_not_exist.final.bin")
        code, out = run(["patch", BASE, outl, "--lang", "en-US"])
        ck("47/47 + --lang: refused", code != 0, "exit=%s" % code)
        ck("47/47 + --lang: wrote nothing", not os.path.exists(outl))

        # 2) synthetic 77A (same length string swap)
        f77 = make_variant(os.path.join(work, "synth77a.bin"), b"M1UKT79A1.79", b"M1UKT77A1.77")
        if not f77:
            ck("77A fixture", False, "version string not found in base")
        else:
            code, out = run(["plan", f77])
            ck("77A: plan exit 2", code == 2, "exit=%s" % code)
            ck("77A: says unsupported", "unsupported platform" in out)
            ck("77A: no patch state", "patch state" not in out)

            code, out = run(["plan", f77, "--inspect"])
            ck("77A --inspect: exit 2", code == 2, "exit=%s" % code)

            outp = os.path.join(work, "should_not_exist.final.bin")
            code, out = run(["patch", f77, outp])
            ck("77A: patch refused", code != 0, "exit=%s" % code)
            ck("77A: patch wrote nothing", not os.path.exists(outp))

        # 3) unknown platform (version string gone)
        fuk = make_variant(os.path.join(work, "unknown.bin"), b"M1UKT79A1.79", b"X1UKT00A1.00")
        if fuk:
            code, out = run(["plan", fuk])
            ck("unknown: plan exit 2", code == 2, "exit=%s" % code)
            ck("unknown: no patch state", "patch state" not in out)

        # 4) 79A platform but the Setup volume is unreadable: plan must say
        #    "not evaluated" and exit 2 (this is the v1.0.4 layout-failure path)
        fbr = os.path.join(work, "broken_setup.bin")
        data = bytearray(open(BASE, "rb").read())
        sys.path.insert(0, os.path.dirname(BIOSKIT))
        import bioskit
        _vol, rec = bioskit.volume(bytes(data))
        if rec is None:
            ck("79A broken Setup fixture", False, "compressed volume not found")
        else:
            data[rec["offset"] + 24 + 64] ^= 0xFF   # break the Setup volume LZMA body
            with open(fbr, "wb") as f:
                f.write(data)
            code, out = run(["plan", fbr])
            ck("79A broken Setup: exit 2", code == 2, "exit=%s" % code)
            ck("79A broken Setup: not evaluated", "not evaluated" in out)
            ck("79A broken Setup: no patch table", "patch state: " not in out)

            outp2 = os.path.join(work, "broken_should_not_exist.final.bin")
            code, out = run(["patch", fbr, outp2])
            ck("79A broken Setup: patch refused", code != 0, "exit=%s" % code)
            ck("79A broken Setup: patch wrote nothing", not os.path.exists(outp2))

        # 5) SKU slot is a truncated serial: --sku must refuse, never write
        fts = make_truncated_sku_fixture(os.path.join(work, "truncated_sku.bin"))
        if not fts:
            ck("truncated SKU fixture", False, "cannot build fixture")
        else:
            outt = os.path.join(work, "truncated_should_not_exist.final.bin")
            code, out = run(["identity", fts, outt, "--sku", "NEWSERI01"])
            ck("truncated serial: --sku refused", code != 0, "exit=%s" % code)
            ck("truncated serial: --sku wrote nothing", not os.path.exists(outt))
    finally:
        for name in os.listdir(work):
            try:
                os.remove(os.path.join(work, name))
            except OSError:
                pass
        try:
            os.rmdir(work)
        except OSError:
            pass

    bad = [c for c in checks if not c[1]]
    for name, ok, detail in checks:
        print("%-30s %s%s" % (name, "OK" if ok else "FAILED", ("  " + detail) if detail and not ok else ""))
    if bad:
        print("\nREGRESS FAILED - %d/%d" % (len(bad), len(checks)))
        return 1
    print("\nREGRESS OK - %d checks; plan refuses non-79A/unreadable-Setup; "
          "--sku refuses truncated serial; patch --lang refuses 47/47." % len(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
