#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bioskit - patch a NEC8 / M720q / M920q dump (modify-and-hijack mode).

    python scripts/bioskit.py plan my_dump.bin
    python scripts/bioskit.py patch my_dump.bin out.bin --lang zh-cht
    python scripts/bioskit.py identity my_dump.bin out.bin --serial ... --uuid auto --mac ...
    python scripts/bioskit.py defaults my_dump.bin --show   # first-boot writes disabled
    python scripts/bioskit.py verify-readback out.bin readback.bin

Only the Setup module and the requested NVRAM fields change; output never
overwrites the input.
"""
import argparse
import json
import os
import subprocess
import sys
import uuid as _uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOLS = os.path.join(ROOT, "tools")
PATCH = os.path.join(ROOT, "patch", "setup_v15.json")
NVRAM_LO, NVRAM_HI = 0x400000, 0x4A0000
SETUP_GUID = "899407d7-99fe-43d8-9a21-79ec328cac21"
SUPPORTED_LANGS = ("zh-cht", "en-US", "fr-FR")  # fr-FR is built in; exposed by a menu bug
RECOVERY_SHA = "fb29b5e3a2875b9d676622d34482f497cea2f6e3c1b5361a4bfd2fae97e7082c"

sys.path.insert(0, TOOLS)
import ffsdiff
import kitlib


def sha256(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def volume(img):
    idx, order = ffsdiff.walk(bytes(img))
    for k in order:
        for r in idx[k]:
            body = bytes(img)[r["offset"] + 24:r["offset"] + r["size"]]
            secs = list(ffsdiff.iter_sections(body))
            if len(secs) == 1 and secs[0]["type"] in (0x01, 0x02):
                try:
                    vol = ffsdiff.decompress_section(secs[0])
                except Exception:
                    continue
                if len(vol) > 1 << 20:
                    return vol, r
    return None, None


def pe32(img):
    idx, order = ffsdiff.walk(bytes(img))
    for k in order:
        for r in idx[k]:
            if r["guid"] == SETUP_GUID:
                return ffsdiff.find_pe32(r["body"])
    return None


def require_platform(img):
    plat, why = kitlib.platform(img)
    if plat != "nec8-79a":
        sys.exit("unsupported platform: %s (%s); need NEC8/M720q 79A single-chip"
                 % (plat, why))
    return plat


def patch_state(img):
    """Return (total, applied, pending_edits, odd) for the 47-edit table."""
    want = json.load(open(PATCH, encoding="utf-8"))["edits"]
    try:
        pe = pe32(img)
    except Exception:
        # unsupported layout/compression: the table cannot be matched at all
        return None
    if not pe:
        return None
    applied, pending_edits, odd = 0, [], []
    for off, old, new in want:
        cur = pe[off] if off < len(pe) else None
        if cur == new:
            applied += 1
        elif cur == old:
            pending_edits.append([off, old, new])
        else:
            odd.append((off, old, new, cur))
    return len(want), applied, pending_edits, odd


def same_path(a, b):
    try:
        return os.path.samefile(a, b)
    except OSError:
        return (os.path.normcase(os.path.realpath(os.path.abspath(a))) ==
                os.path.normcase(os.path.realpath(os.path.abspath(b))))


def _serialnum_warnings(entries):
    bad = {}
    for p, l, model, serial in entries:
        if l != 43:
            bad[l] = bad.get(l, 0) + 1
    for l, n in sorted(bad.items()):
        print("  ! %d SerialNUM record(s) have %d B, expected 43; "
              "layout unknown, identity will skip" % (n, l))


def _plan_report(data, check_patch=True):
    """Read-only diagnostic body; safe on any 16 MiB image.

    check_patch=False is used by `plan --inspect` on an unsupported platform:
    matching the 79A table against, say, a 77A image would report "0/47 stock"
    and invite exactly the "looks compatible, let me patch it" move the skill
    forbids, so it is not evaluated at all.
    """
    for base, st in kitlib.states(data):
        print("store    : 0x%X state=0x%02X  (0xE0=backup, 0xF0=active)" % (base, st))
    for p, l in kitlib.stray_setups(data):
        print("! ignored stray Setup @0x%X (%d B, too small for known keys)" % (p, l))
    oem, oem_detail = kitlib.oem_hint(data)
    print("\nOEM hint  : %s (%s)" % (oem, oem_detail))
    print("            compare references/MODELS.md; confirm with the human; not a platform verdict")
    print("\nidentity:")
    for name, p, attr, ln, val in kitlib.identity_show(data):
        if name in kitlib.UUID_NAMES and ln == 16:
            shown = str(_uuid.UUID(bytes_le=val))
        else:
            shown = repr(val.rstrip(b"\x00"))
        hint = kitlib.role_hint(data, name, val)
        if hint:
            shown += "  [%s]" % hint
        print("  %-22s @0x%06X attr=0x%02X %2dB  %s" % (name, p, attr, ln, shown))
    lens = kitlib.identity_lengths(data)
    if lens:
        print("lengths  :", ", ".join(
            "%s=%s" % (k, "/".join(str(x) for x in v)) for k, v in lens.items()))
    print("\nMAC      :", data[0x1000:0x1006].hex(":"), "/", data[0x2000:0x2006].hex(":"))
    print("\nSerialNUM (model / serial):")
    entries = kitlib.serialnum_entries(data)
    for p, l, model, serial in entries:
        print("  @0x%06X %2dB  model=%r serial=%r" % (p, l, model, serial))
    _serialnum_warnings(entries)
    bad = kitlib.serialnum_consistency(data)
    if bad:
        print("! SerialNUM != model + serial: " + "; ".join(bad[:4])
              + (" ..." if len(bad) > 4 else ""))
    elif not kitlib.serialnum_verified(data):
        print("SerialNUM : unverified (no complete 43-byte SerialNUM + model/serial source check was possible)")
    else:
        print("SerialNUM : consistent with model + serial")
    print("\nSetup values (now / default):")
    for scope, base, p, vals in kitlib.setup_show(data):
        print("  %-7s @0x%06X %s" % (scope, p, vals))
    reason = None
    if check_patch:
        try:
            pe = pe32(data)
        except Exception as e:            # unsupported layout/compression
            pe, reason = None, "%s: %s" % (e.__class__.__name__, e)
        if pe is None and reason is None:
            reason = "Setup PE32 not found in this volume"
        if pe:
            code = pe[0x4FF77]
            label = "stock" if code == 0x12 else "suppressed" if code == 0x46 else "unknown"
            print("\nPPR guard: 0x4FF77 = 0x%02X (%s)" % (code, label))
            st = patch_state(data)
            if st:
                total, applied, pending, odd = st
                if odd:
                    state = "mismatch, %d odd" % len(odd)
                elif applied == total:
                    state = "patched"
                elif applied:
                    state = "partial; %d pending" % (total - applied)
                else:
                    state = "stock"
                print("patch state: %d/%d applied (%s)" % (applied, total, state))
        else:
            # platform said 79A but the Setup module could not be reached:
            # say so loudly, and let the caller fail with a non-zero exit.
            print("\nPPR / patch state : not evaluated (%s)" % reason)
    else:
        print("\nPPR / patch state : not evaluated "
              "(unsupported platform - the 79A table does not apply)")
    sys.path.insert(0, TOOLS)
    import lang
    print("\nlanguage:")
    lang.report(data)
    return reason


def cmd_plan(a):
    data = open(a.image, "rb").read()
    plat, why = kitlib.platform(data)
    print("platform :", plat, "-", why)
    if plat != "nec8-79a":
        if getattr(a, "inspect", False):
            print("\n! READ-ONLY DIAGNOSTIC: this skill does not support %s.\n"
                  "! The lines below are for triage only - nothing can be written to this\n"
                  "! image, and no 79A offset applies to it. See references/PLATFORM.md."
                  % plat)
            if len(data) == 0x1000000:
                _plan_report(data, check_patch=False)
            else:
                print("! image is not 16 MiB; no further diagnostic")
        print("\n! unsupported platform: need M1UKT 79A (single 16 MiB SPI)")
        sys.exit(2)
    reason = _plan_report(data)
    if reason:
        print("\n! patch state could not be evaluated on this image.")
        print("! %s" % reason)
        print("! The 47-edit table cannot be matched, so this image is treated as unsupported:")
        print("! stop and report it instead of patching. See references/PLATFORM.md.")
        sys.exit(2)


def cmd_patch(a):
    if a.lang and a.lang not in SUPPORTED_LANGS:
        sys.exit("language %r is not confirmed: use zh-cht/en-US/fr-FR" % a.lang)
    if a.language_menu and not a.i_know_it_breaks_language:
        sys.exit("--language-menu is disabled: it exposes the Setup Language item, which "
                 "resets the UI to en-US on first interaction; use `lang --set` instead")
    if same_path(a.image, a.out):
        sys.exit("output must differ from input; input is never modified")
    src = open(a.image, "rb").read()
    require_platform(src)
    st = patch_state(src)
    if st is None:
        sys.exit("patch: Setup PE32 not found or not decodable in this image "
                 "(unsupported layout/compression); see references/PLATFORM.md")
    total, applied, pending_edits, odd = st
    if odd:
        off, old, new, cur = odd[0]
        sys.exit("patch: %d edit(s) do not match this image; first 0x%X expected 0x%02X, found %s"
                 % (len(odd), off, old, "EOF" if cur is None else "0x%02X" % cur))
    if applied == total:
        if a.lang or a.language_menu:
            sys.exit("patch: already patched (%d/%d); language/menu edits were NOT applied "
                     "and no output was written. Run `bioskit.py lang <input> <output> "
                     "--set <tag>` if the live language is not already the target."
                     % (applied, total))
        print("patch: already patched (%d/%d); use identity/lang, do not re-run patch"
              % (applied, total))
        print("no output written; use the input as final if no further step is needed.")
        return
    if applied:
        print("patch: %d/%d already applied; applying %d remaining edit(s)"
              % (applied, total, len(pending_edits)))
    tmp = a.out + ".bioskit-tmp"
    tmpjson = a.out + ".pending.json"
    if os.path.exists(tmp):
        os.remove(tmp)
    with open(tmpjson, "w", encoding="utf-8") as f:
        json.dump({"edits": pending_edits}, f)
    cmd = [sys.executable, os.path.join(TOOLS, "build_image.py"),
           a.image, tmp, "--setup-json", tmpjson]
    if a.language_menu:
        cmd.append("--unlock-language")
    rc = subprocess.call(cmd)
    if os.path.exists(tmpjson):
        os.remove(tmpjson)
    if rc != 0:
        if os.path.exists(tmp):
            os.remove(tmp)
        sys.exit(rc)

    out = open(tmp, "rb").read()
    problems = []
    if len(out) != len(src):
        problems.append("image size changed")
    nvr_before = out[NVRAM_LO:NVRAM_HI] == src[NVRAM_LO:NVRAM_HI]
    if not a.lang and not nvr_before:
        problems.append("NVRAM changed (it must not)")

    v1, _ = volume(src)
    v2, r2 = volume(out)
    diff = [i for i in range(min(len(v1), len(v2))) if v1[i] != v2[i]]
    if len(v1) != len(v2):
        problems.append("decompressed volume size changed")
    expected = len(pending_edits) + (3 if a.language_menu else 0)
    if len(diff) != expected:
        problems.append("%d bytes changed, expected %d" % (len(diff), expected))
    if r2["type"] != 0x0B or (sum(r2["header"]) & 0xFF) != 0xA2:
        problems.append("FFS header is wrong")

    if a.lang:
        data = bytearray(out)
        import lang
        n = lang.set_default_tag(data, a.lang)
        m = lang.set_live_payload(data, a.lang)
        ok = lang.env_ok(data, a.lang)
        if n == 0 and m == 0:
            problems.append("no language record found")
        else:
            if not ok:
                problems.append("language environment not ready (PlatformLastLangCodes / skip-language-setup)")
            out = bytes(data)
            open(tmp, "wb").write(out)
            print("language: template %d, live %d -> %s (%s)"
                  % (n, m, a.lang, "env ok" if ok else "ENV MISSING"))

    if problems:
        for p in problems:
            print("! " + p)
        if os.path.exists(tmp):
            os.remove(tmp)
        sys.exit(1)
    os.replace(tmp, a.out)
    print("volume diffs : %d (expected %d)" % (len(diff), expected))
    print("NVRAM        : %s" % ("only language fields" if a.lang else
                                 ("untouched" if nvr_before else "CHANGED")))
    print("sha256       : %s" % sha256(a.out))
    print("\npatch: OK - only the intended bytes changed")


def cmd_identity(a):
    data = bytearray(open(a.image, "rb").read())
    if a.show:
        for name, p, attr, ln, val in kitlib.identity_show(data):
            if name in kitlib.UUID_NAMES and ln == 16:
                shown = str(_uuid.UUID(bytes_le=val))
            else:
                shown = repr(val.rstrip(b"\x00"))
            hint = kitlib.role_hint(data, name, val)
            if hint:
                shown += "  [%s]" % hint
            print("  %-22s @0x%06X attr=0x%02X %2dB  %s" % (name, p, attr, ln, shown))
        print("MAC      :", data[0x1000:0x1006].hex(":"), "/", data[0x2000:0x2006].hex(":"))
        entries = kitlib.serialnum_entries(data)
        for p, l, model, serial in entries:
            print("  SerialNUM @0x%06X %2dB model=%r serial=%r" % (p, l, model, serial))
        _serialnum_warnings(entries)
        bad = kitlib.serialnum_consistency(data)
        if bad:
            print("! SerialNUM != model + serial: " + "; ".join(bad[:4])
                  + (" ..." if len(bad) > 4 else ""))
        elif not kitlib.serialnum_verified(data):
            print("SerialNUM : unverified (no complete 43-byte SerialNUM + model/serial source check was possible)")
        else:
            print("SerialNUM : consistent with model + serial")
        lens = kitlib.identity_lengths(data)
        if lens:
            print("lengths  :", ", ".join(
                "%s=%s" % (k, "/".join(str(x) for x in v)) for k, v in lens.items()))
    if not any((a.model, a.serial, a.family, a.sku, a.uuid, a.mac)):
        if a.show:
            return
        sys.exit("nothing to change; use --show to inspect")
    if not a.out:
        sys.exit("identity change needs an output path")
    if same_path(a.image, a.out):
        sys.exit("output must differ from input")
    require_platform(data)
    if a.allow_unequal:
        print("! --allow-unequal-length: unequal values are NUL-padded (equal-length check given up).")
        print("! only when the user explicitly asked for this; do not suggest or default to it.")
        actual = sha256(a.image)
        if actual != RECOVERY_SHA:
            print("! input is NOT the bundled recovery base (sha256 %s)" % actual)
            print("! continuing because the flag was explicit; double-check what you are doing.")
    else:
        errs = kitlib.check_equal_lengths(
            data, model=a.model, serial=a.serial, family=a.family, sku=a.sku,
            overwrite_mtm=a.overwrite_mtm)
        if errs:
            for e in errs:
                print("! " + e)
            print("identity: equal-length only; output NOT written. "
                  "(only if the user explicitly asks to give up equal-length: "
                  "--allow-unequal-length)")
            sys.exit(1)
    try:
        done, warns = kitlib.set_identity(
            data, model=a.model, serial=a.serial, family=a.family,
            sku=a.sku, uuid_value=a.uuid, mac=a.mac,
            overwrite_mtm=a.overwrite_mtm, pad=a.allow_unequal)
    except Exception as e:
        sys.exit("identity: %s" % e)
    for w in warns:
        print("! " + w)
    if warns and not a.allow_partial:
        print("identity: partial write (%d field(s)); output NOT written." % done)
        print("  pass --allow-partial to write anyway, or --overwrite-mtm to allow the MTM write")
        sys.exit(1)
    if done == 0:
        sys.exit("identity: nothing changed")
    issues = kitlib.serialnum_issues(data)
    bad = [message for kind, message in issues]
    hard = [message for kind, message in issues if kind != "mismatch"]
    if issues:
        if a.allow_serialnum_mismatch and not hard:
            print("! SerialNUM still inconsistent (explicitly allowed): " + "; ".join(bad[:4]))
            print("! --allow-serialnum-mismatch: user explicitly allowed this; record it in the manifest.")
        else:
            for e in bad:
                print("! " + e)
            if hard:
                print("identity: source-record inconsistency cannot be bypassed by "
                      "--allow-serialnum-mismatch; output NOT written.")
            else:
                print("identity: SerialNUM must equal model + serial; output NOT written.")
                print("  only after the user confirms model/serial are correct: "
                      "--allow-serialnum-mismatch")
            sys.exit(1)
    if a.serial and not kitlib.serialnum_verified(data):
        print("! the serial write would leave no complete 43-byte SerialNUM + "
              "uniquely identifiable model/serial source check")
        print("! a source slot may have been skipped or the value may not match it; "
              "output NOT written")
        print("identity: serial write refused; do not claim the image is complete")
        sys.exit(1)
    tmp = a.out + ".bioskit-tmp"
    with open(tmp, "wb") as f:
        f.write(bytes(data))
    os.replace(tmp, a.out)
    print("identity fields changed:", done)
    if warns:
        print("identity: partial write allowed (--allow-partial)")
    if issues:
        print("identity: SerialNUM mismatch allowed (--allow-serialnum-mismatch)")
    print("sha256:", sha256(a.out))


def _parse_changes(items):
    out = {}
    for s in items:
        if "=" not in s:
            raise ValueError("want key=on|off, got %r" % s)
        k, v = s.split("=", 1)
        k = k.strip().lower()
        v = v.strip().lower()
        if v in ("on", "1", "true", "yes", "enable", "enabled"):
            out[k] = 1
        elif v in ("off", "0", "false", "no", "disable", "disabled"):
            out[k] = 0
        else:
            raise ValueError("%s: value must be on/off" % s)
    return out


def cmd_defaults(a):
    data = bytearray(open(a.image, "rb").read())
    if a.show:
        for scope, base, p, vals in kitlib.setup_show(data):
            print("  %-7s @0x%06X %s" % (scope, p, vals))
    try:
        now_changes = _parse_changes(a.now)
        default_changes = _parse_changes(a.default)
    except ValueError as e:
        sys.exit(str(e))
    if not now_changes and not default_changes:
        if a.show:
            return
        sys.exit("nothing to change; use --now key=on --default key=off")
    if not a.out:
        sys.exit("defaults change needs an output path")
    if not a.experimental:
        sys.exit("defaults: first-boot Setup writes are disabled on this firmware; "
                 "flash the BIOS, then set CSM/Above 4G manually in BIOS Setup")
    if same_path(a.image, a.out):
        sys.exit("output must differ from input")
    require_platform(data)
    try:
        n = 0
        if now_changes:
            n += kitlib.set_defaults(data, now_changes, now=True, default=False)
        if default_changes:
            n += kitlib.set_defaults(data, default_changes, now=False, default=True)
    except Exception as e:
        sys.exit("defaults: %s" % e)
    open(a.out, "wb").write(bytes(data))
    print("changed %d byte(s): now=%s default=%s" % (n, now_changes, default_changes))
    print("sha256:", sha256(a.out))


def cmd_lang(a):
    data = bytearray(open(a.image, "rb").read())
    if len(data) != 0x1000000:
        sys.exit("expected a 16 MiB full dump")
    import lang
    if a.set:
        if a.set not in SUPPORTED_LANGS:
            sys.exit("language %r is not confirmed: use zh-cht/en-US/fr-FR" % a.set)
        if not a.out:
            sys.exit("--set needs an output path: bioskit lang in.bin out.bin --set zh-cht")
        if same_path(a.image, a.out):
            sys.exit("output must differ from input")
        require_platform(data)
        n = lang.set_default_tag(data, a.set)
        m = lang.set_live_payload(data, a.set)
        if n == 0 and m == 0:
            sys.exit("no language record found")
        ok = lang.env_ok(data, a.set)
        print("template %d, live %d -> %s (%s)" % (n, m, a.set, "env ok" if ok else "ENV MISSING"))
        if not ok:
            sys.exit("language environment not ready; output not written")
        tmp = a.out + ".bioskit-tmp"
        with open(tmp, "wb") as f:
            f.write(bytes(data))
        os.replace(tmp, a.out)
    lang.report(data)


def cmd_verify_readback(a):
    built = open(a.built, "rb").read()
    back = open(a.readback, "rb").read()
    problems, nv = kitlib.verify_readback(built, back)
    print("built   :", a.built, len(built), sha256(a.built))
    print("readback:", a.readback, len(back), sha256(a.readback))
    print("NVRAM bytes differing:", nv)
    if problems:
        for p in problems:
            print("! " + p)
        sys.exit(1)
    print("readback: OK - outside NVRAM is byte-identical")


def cmd_map(a):
    data = open(a.image, "rb").read()
    rows = []
    if a.names:
        for nm in a.names:
            rows += kitlib.copy_map(data, nm)
    else:
        rows = kitlib.copy_map(data, None)
    if not rows:
        sys.exit("map: no records found")
    print("%-24s %-10s %-10s %-6s %-5s %-8s %4s  %-28s %s" %
          ("name", "offset", "bank", "state", "attr", "kind", "len", "value", "flag"))
    for n, p, base, state, attr, kind, l, val, cur, stale in rows:
        flag = "current" if cur else ("stale" if stale else "")
        if n == "Setup" and l < kitlib.MIN_SETUP_LEN:
            flag = "stray"
        if l > 16:
            shown = "%s... (%d B)" % (val[:8].hex(" "), l)
        else:
            shown = repr(val)
        print("%-24s 0x%06X   0x%06X   0x%02X   0x%02X  %-8s %4d  %-28s %s" %
              (n, p, base, 0 if state is None else state, attr, kind, l, shown, flag))
    print("\n  flag: current = the copy the firmware should read; stale = old log entry")

def cmd_same(a):
    x = open(a.left, "rb").read()
    y = open(a.right, "rb").read()
    hx, hy = sha256(a.left), sha256(a.right)
    print("left :", a.left, len(x), hx)
    print("right:", a.right, len(y), hy)
    if len(x) == len(y) and hx == hy:
        print("identical: %d bytes" % len(x))
        return
    if len(x) != len(y):
        print("! size differs: %d vs %d" % (len(x), len(y)))
        sys.exit(1)
    diff = [i for i in range(len(x)) if x[i] != y[i]]
    ranges = []
    for i in diff:
        if ranges and i == ranges[-1][1] + 1:
            ranges[-1][1] = i
        else:
            ranges.append([i, i])
    print("! %d byte(s) differ in %d range(s)" % (len(diff), len(ranges)))
    for s, e in ranges[:10]:
        print("   0x%06X..0x%06X (%d B)" % (s, e, e - s + 1))
    if len(ranges) > 10:
        print("   ... %d more range(s)" % (len(ranges) - 10))
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser(prog="bioskit", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("plan", help="inspect platform, identity, Setup, language")
    p.add_argument("image")
    p.add_argument("--inspect", action="store_true",
                   help="on an unsupported platform (e.g. 77A) still print the read-only "
                        "diagnostic (identity/lengths/patch state); still exits 2, nothing "
                        "can be written")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("patch", help="apply the 47-byte menu + PPR patch")
    p.add_argument("image")
    p.add_argument("out")
    p.add_argument("--lang", help="also switch the UI language, e.g. zh-cht")
    p.add_argument("--language-menu", action="store_true",
                   help="disabled: exposing Setup Language breaks PlatformLang (see --i-know-it-breaks-language)")
    p.add_argument("--i-know-it-breaks-language", action="store_true",
                   help="escape hatch for --language-menu; not recommended")
    p.set_defaults(func=cmd_patch)

    p = sub.add_parser("identity", help="change model/serial/family/SKU/UUID/MAC")
    p.add_argument("image")
    p.add_argument("out", nargs="?")
    p.add_argument("--model")
    p.add_argument("--serial")
    p.add_argument("--family")
    p.add_argument("--sku",
                   help="write DmiVar0100010700 after the serial-slot guard and suppress "
                        "--serial write to that record; --serial with the same value is the "
                        "synchronized exception; most users should not set it")
    p.add_argument("--uuid", help="UUID string or 'auto'")
    p.add_argument("--mac", help="explicit MAC (no auto; AI may generate one)")
    p.add_argument("--overwrite-mtm", action="store_true",
                   help="explicitly add DmiVar0100010700 to --serial's write targets "
                        "even if it looks like a real MTM (still subject to length checks)")
    p.add_argument("--allow-partial", action="store_true",
                   help="write the image even if some slots were skipped (warnings)")
    p.add_argument("--allow-serialnum-mismatch", action="store_true",
                   help="only after the user 1) confirms model/serial are correct and "
                        "2) accepts this specific mismatch; requires an independently "
                        "identifiable serial source; never bypasses source disagreements")
    p.add_argument("--allow-unequal-length", dest="allow_unequal", action="store_true",
                   help="only when the user explicitly asks to give up equal-length checking; "
                        "NUL-pads values")
    p.add_argument("--show", action="store_true")
    p.set_defaults(func=cmd_identity)

    p = sub.add_parser("defaults", help="change Setup defaults / current values")
    p.add_argument("image")
    p.add_argument("out", nargs="?")
    p.add_argument("--now", action="extend", nargs="+", default=[], metavar="KEY=ON|OFF")
    p.add_argument("--default", action="extend", nargs="+", default=[], metavar="KEY=ON|OFF")
    p.add_argument("--show", action="store_true")
    p.add_argument("--experimental", action="store_true",
                   help="allow unreliable first-boot Setup writes (not recommended)")
    p.set_defaults(func=cmd_defaults)

    p = sub.add_parser("lang", help="show or set the UI language")
    p.add_argument("image")
    p.add_argument("out", nargs="?")
    p.add_argument("--set")
    p.set_defaults(func=cmd_lang)

    p = sub.add_parser("verify-readback", help="compare built image with programmer readback")
    p.add_argument("built")
    p.add_argument("readback")
    p.set_defaults(func=cmd_verify_readback)

    p = sub.add_parser("map", help="show every physical copy of a variable (or all)")
    p.add_argument("image")
    p.add_argument("names", nargs="*", metavar="NAME")
    p.set_defaults(func=cmd_map)

    p = sub.add_parser("same", help="compare two dumps byte-for-byte (two reads of one chip)")
    p.add_argument("left")
    p.add_argument("right")
    p.set_defaults(func=cmd_same)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
