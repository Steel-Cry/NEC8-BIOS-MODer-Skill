#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI gate regression: `plan` must refuse a non-79A image (exit 2),
a 79A image whose Setup volume cannot be read must exit 2 with
"not evaluated" (never exit 0 with a partial patch state), and
`identity --sku` must refuse a SKU slot that actually carries a
(possibly truncated) serial, and `plan` must print the OEM hint for a NEC
sample while not doing so for a markerless variant.  A second `patch --lang`
on a 47/47 image must fail instead of silently doing nothing.  A SerialNUM
mismatch needs the explicit `--allow-serialnum-mismatch` flag; the old
`--allow-unequal-length` flag must not bypass it.  Mixed serial-field layouts
must compare/write only the identified serial source, and a missing SerialNUM
or a hard source disagreement must not be reported/allowed as consistent.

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


def make_serialnum_mismatch_fixture(path):
    """Change one SerialNUM serial segment so model + serial no longer match it."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    for p, n, d, l, s in kitlib.records(data):
        if n == kitlib.SERIALNUM_NAME and l == 43:
            pos = d + 20
            old = data[pos]
            data[pos] = ord("X") if old != ord("X") else ord("Y")
            with open(path, "wb") as f:
                f.write(data)
            return path
    return None


def _mixed_serial_data():
    """Model the real NEC8/77A pattern: 0100010700 is the 9-char serial while
    the three legacy SERIAL_NAMES slots hold three different long identifiers."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    serial = b"SER123456"
    for p, n, d, l, s in kitlib.records(data):
        if n == kitlib.SERIALNUM_NAME and l == 43:
            data[d + 20:d + 43] = serial + b"\x00" * (23 - len(serial))
        elif n in kitlib.SERIAL_NAMES:
            fill = b"B" if n == "DmiVar0200020700" else b"A"
            data[d:d + l] = fill * (l - 1) + b"\x00"
        elif n in kitlib.SKU_NAMES:
            if l == 10:
                data[d:d + l] = serial + b"\x00" * (l - len(serial))
            else:
                data[d:d + l] = b"8" * l
    return data


def make_mixed_serial_fixture(path):
    data = _mixed_serial_data()
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_serial_source_ambiguous_fixture(path):
    """Mixed fields + wrong SerialNUM: no independent serial source remains."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = _mixed_serial_data()
    for p, n, d, l, s in kitlib.records(data):
        if n == kitlib.SERIALNUM_NAME and l == 43:
            data[d + 20:d + 43] = b"XXXXXXXXX" + b"\x00" * 14
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_no_legacy_serial_fixture(path):
    """Mixed fields with the legacy SERIAL_NAMES records renamed away."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = _mixed_serial_data()
    found = False
    for p, n, d, l, s in kitlib.records(data):
        if n not in kitlib.SERIAL_NAMES:
            continue
        noff = data.find(n.encode() + b"\x00", p + 10, p + 80)
        if noff < 0:
            return None
        new_name = (n[:6] + "X" + n[7:]).encode()
        data[noff:noff + len(n)] = new_name
        found = True
    if not found:
        return None
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_sku_non_serial_fixture(path):
    """Serial source is the legacy fields; the SKU slots are non-serial MTM-like values."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    for p, n, d, l, s in kitlib.records(data):
        if n in kitlib.SKU_NAMES:
            value = b"MTM" + b"0" * (l - 3)
            data[d:d + l] = value
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_uniform_serial_fixture(path):
    """All serial/SKU fields carry one old serial, so --sku X --serial X can be tested."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    old = b"OLD123456"
    for p, n, d, l, s in kitlib.records(data):
        if n == kitlib.SERIALNUM_NAME and l == 43:
            data[d + 20:d + 43] = old + b"\x00" * (23 - len(old))
        elif n in kitlib.SERIAL_NAMES or n in kitlib.SKU_NAMES:
            if l < len(old):
                return None
            data[d:d + l] = old + b"\x00" * (l - len(old))
    with open(path, "wb") as f:
        f.write(data)
    return path


def make_model_disagree_fixture(path):
    """Corrupt one model record copy; this must remain a hard refusal."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    for p, n, d, l, s in kitlib.records(data):
        if n in kitlib.MODEL_NAMES:
            old = data[d]
            data[d] = ord("Q") if old != ord("Q") else ord("P")
            with open(path, "wb") as f:
                f.write(data)
            return path
    return None


def make_no_serialnum_fixture(path):
    """Rename every SerialNUM record (same length) so no SerialNUM remains."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = bytearray(open(BASE, "rb").read())
    found = False
    for p, n, d, l, s in kitlib.records(data):
        if n != kitlib.SERIALNUM_NAME:
            continue
        noff = data.find(b"SerialNUM\x00", p + 10, p + 80)
        if noff < 0:
            return None
        data[noff:noff + 9] = b"SerialNUX"
        found = True
    if not found:
        return None
    with open(path, "wb") as f:
        f.write(data)
    return path


def serial_other_bytes(path):
    """Raw bytes of the three legacy serial fields that the source must not hit."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = open(path, "rb").read()
    return b"".join(bytes(data[d:d + l]) for p, n, d, l, s in kitlib.records(data)
                    if n in kitlib.SERIAL_NAMES)


def sku_values(path):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import kitlib
    data = open(path, "rb").read()
    return sorted(kitlib._text(data[d:d + l]) for p, n, d, l, s in kitlib.records(data)
                  if n in kitlib.SKU_NAMES)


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
        outlm1 = os.path.join(work, "already_patched_language_menu_should_not_exist.final.bin")
        outlm2 = os.path.join(work, "already_patched_language_menu_bypass_should_not_exist.final.bin")
        code1, out1 = run(["patch", BASE, outlm1, "--language-menu"])
        code2, out2 = run(["patch", BASE, outlm2, "--language-menu",
                          "--i-know-it-breaks-language"])
        ck("47/47 + --language-menu: disabled/refused with and without bypass",
           code1 != 0 and not os.path.exists(outlm1) and "is disabled" in out1
           and code2 != 0 and not os.path.exists(outlm2) and "already patched" in out2,
           "exit=%s/%s" % (code1, code2))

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

        # 6) explicit SerialNUM mismatch override: default refused, explicit flag
        #    writes, but it must not widen equal-length or the older length bypass.
        fsn = make_serialnum_mismatch_fixture(os.path.join(work, "serialnum_mismatch.bin"))
        if not fsn:
            ck("SerialNUM mismatch fixture", False, "cannot build fixture")
        else:
            code, out = run(["plan", fsn])
            ck("SerialNUM mismatch: plan still reports it",
               code == 0 and "SerialNUM != model + serial" in out,
               "exit=%s" % code)

            out_no = os.path.join(work, "serialnum_no_flag_should_not_exist.bin")
            code, out = run(["identity", fsn, out_no, "--mac", "02:11:22:33:44:55"])
            ck("SerialNUM mismatch: no flag refuses",
               code != 0 and not os.path.exists(out_no),
               "exit=%s" % code)

            out_yes = os.path.join(work, "serialnum_explicit_flag.bin")
            code, out = run(["identity", fsn, out_yes, "--mac", "02:11:22:33:44:55",
                             "--allow-serialnum-mismatch"])
            ck("SerialNUM mismatch: explicit flag writes",
               code == 0 and os.path.exists(out_yes)
               and "explicitly allowed" in out,
               "exit=%s" % code)

            out_len = os.path.join(work, "serialnum_flag_must_not_relax_length.bin")
            code, out = run(["identity", fsn, out_len, "--serial", "SHORT",
                             "--allow-serialnum-mismatch"])
            ck("SerialNUM flag does not relax equal-length",
               code != 0 and not os.path.exists(out_len),
               "exit=%s" % code)

            out_old = os.path.join(work, "serialnum_old_flag_must_not_bypass.bin")
            code, out = run(["identity", fsn, out_old, "--mac", "02:11:22:33:44:55",
                             "--allow-unequal-length"])
            ck("old length flag no longer bypasses SerialNUM",
               code != 0 and not os.path.exists(out_old)
               and "--allow-serialnum-mismatch" in out,
               "exit=%s" % code)

        # 7) real mixed-serial pattern: 0100010700 is the serial; the three
        #    legacy SERIAL_NAMES fields are different long identifiers.
        fmix = make_mixed_serial_fixture(os.path.join(work, "mixed_serial.bin"))
        if not fmix:
            ck("mixed serial fixture", False, "cannot build fixture")
        else:
            code, out = run(["plan", fmix])
            ck("mixed serial: plan verifies the real source",
               code == 0 and "SerialNUM : consistent" in out
               and "serial records disagree" not in out
               and "serial=9" in out and "serial_other=" in out,
               "exit=%s" % code)

            out_ok = os.path.join(work, "mixed_serial_ok.bin")
            code, out = run(["identity", fmix, out_ok, "--serial", "NEW123456"])
            code2, out2 = run(["plan", out_ok]) if os.path.exists(out_ok) else (1, "")
            ck("mixed serial: normal write changes only the real source",
               code == 0 and os.path.exists(out_ok)
               and serial_other_bytes(out_ok) == serial_other_bytes(fmix)
               and code2 == 0 and "SerialNUM : consistent" in out2,
               "exit=%s plan=%s" % (code, code2))

            out_pad = os.path.join(work, "mixed_serial_pad.bin")
            code, out = run(["identity", fmix, out_pad, "--serial", "NEW654321",
                             "--allow-unequal-length"])
            code2, out2 = run(["plan", out_pad]) if os.path.exists(out_pad) else (1, "")
            ck("mixed serial: dropping equal-length does not widen the target",
               code == 0 and os.path.exists(out_pad)
               and serial_other_bytes(out_pad) == serial_other_bytes(fmix)
               and code2 == 0 and "SerialNUM : consistent" in out2,
               "exit=%s plan=%s" % (code, code2))

        # 8) source-record disagreement is hard: the SerialNUM mismatch flag
        #    must not bypass it.
        fmd = make_model_disagree_fixture(os.path.join(work, "model_disagree.bin"))
        fsa = make_serial_source_ambiguous_fixture(
            os.path.join(work, "serial_source_ambiguous.bin"))
        if not fmd or not fsa:
            ck("model disagreement fixture", False, "cannot build fixture")
        else:
            out_md = os.path.join(work, "model_disagree_should_not_exist.bin")
            code, out = run(["identity", fmd, out_md, "--mac", "02:11:22:33:44:55",
                             "--allow-serialnum-mismatch"])
            out_sa = os.path.join(work, "serial_source_ambiguous_should_not_exist.bin")
            code_sa, out_sa_text = run(
                ["identity", fsa, out_sa, "--mac", "02:11:22:33:44:55",
                 "--allow-serialnum-mismatch"])
            ck("source disagreement: mismatch flag cannot bypass",
               code != 0 and not os.path.exists(out_md)
               and "cannot be bypassed" in out
               and code_sa != 0 and not os.path.exists(out_sa)
               and "serial records disagree" in out_sa_text
               and "cannot be bypassed" in out_sa_text,
               "model exit=%s serial exit=%s" % (code, code_sa))

        # 9) no SerialNUM at all must not print "consistent".
        fns = make_no_serialnum_fixture(os.path.join(work, "no_serialnum.bin"))
        if not fns:
            ck("no-SerialNUM fixture", False, "cannot build fixture")
        else:
            code, out = run(["plan", fns])
            ck("no SerialNUM: unverified, never consistent",
               code == 0 and "SerialNUM : unverified" in out
               and "SerialNUM : consistent" not in out,
               "exit=%s" % code)

        # 10) a known-but-unsupported M1UKT version must be named, not called
        #     a bad/unknown dump; it still exits 2 and prints no patch state.
        f73 = make_variant(os.path.join(work, "synth73a.bin"),
                           b"M1UKT79A1.79", b"M1UKT73A1.73")
        if not f73:
            ck("73A fixture", False, "version string not found in base")
        else:
            code, out = run(["plan", f73])
            ck("73A: named unsupported version, no patch state",
               code == 2 and "M1UKT version is present but is not supported" in out
               and "patch state" not in out,
               "exit=%s" % code)

        # 11) --overwrite-mtm is an explicit extra target, not a no-op.
        fsk = make_sku_non_serial_fixture(os.path.join(work, "sku_non_serial.bin"))
        if not fsk:
            ck("SKU non-serial fixture", False, "cannot build fixture")
        else:
            out_no = os.path.join(work, "sku_without_overwrite_should_not_exist.bin")
            code_no, out_no_text = run(["identity", fsk, out_no, "--serial", "SER123456",
                                        "--allow-unequal-length"])
            out_sk = os.path.join(work, "sku_overwrite.bin")
            code, out = run(["identity", fsk, out_sk, "--serial", "SER123456",
                             "--overwrite-mtm", "--allow-unequal-length"])
            code2, out2 = run(["plan", out_sk]) if os.path.exists(out_sk) else (1, "")
            ck("overwrite-mtm: only the explicit run adds the SKU target",
               code_no == 0 and os.path.exists(out_no)
               and sku_values(out_no) == sku_values(fsk)
               and code == 0 and os.path.exists(out_sk)
               and set(sku_values(out_sk)) == {b"SER123456"}
               and code2 == 0 and "SerialNUM : consistent" in out2,
               "without=%s with=%s plan=%s" % (code_no, code, code2))

        # 12) --sku X --serial X may replace a serial-bearing SKU slot because
        #     the same command also updates SerialNUM to the same value.
        funi = make_uniform_serial_fixture(os.path.join(work, "uniform_serial.bin"))
        if not funi:
            ck("uniform serial fixture", False, "cannot build fixture")
        else:
            out_uniform = os.path.join(work, "sku_same_as_serial.bin")
            code, out = run(["identity", funi, out_uniform,
                             "--sku", "NEW123456", "--serial", "NEW123456"])
            code2, out2 = run(["plan", out_uniform]) if os.path.exists(out_uniform) else (1, "")
            ck("--sku with the same --serial value: synchronized change allowed",
               code == 0 and os.path.exists(out_uniform)
               and set(sku_values(out_uniform)) == {b"NEW123456"}
               and code2 == 0 and "SerialNUM : consistent" in out2,
               "exit=%s plan=%s" % (code, code2))

        # 13) changes that leave no complete source check must not be written.
        fnl = make_no_legacy_serial_fixture(os.path.join(work, "no_legacy_serial.bin"))
        if not fnl:
            ck("no-legacy-serial fixture", False, "cannot build fixture")
        else:
            out_nl = os.path.join(work, "half_serial_should_not_exist.bin")
            code, out = run(["identity", fnl, out_nl, "--serial", "N" * 22,
                             "--allow-unequal-length", "--allow-partial"])
            ck("serial write leaving no complete source is refused",
               code != 0 and not os.path.exists(out_nl)
               and "serial write refused" in out,
               "exit=%s" % code)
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
           "--sku refuses truncated serial; SerialNUM mismatch needs explicit flag; "
           "mixed serial sources are not widened; patch --lang refuses 47/47." % len(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
