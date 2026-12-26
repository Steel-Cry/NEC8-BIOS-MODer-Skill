#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Preflight for the NEC8 BIOS Skill.

Verify the package is intact and the critical invariants still hold, before
touching a user's dump.  This is a read-only audit: it never modifies images.

    python scripts/preflight.py

Exit 0 = package is safe to use; non-zero = stop and report.
"""
import hashlib
import json
import os
import sys
import uuid as _uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
PATCH = os.path.join(ROOT, "patch", "setup_v15.json")
SUMS = os.path.join(ROOT, "SHA256SUMS.txt")
problems = []
checks = []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    if not ok:
        problems.append("%s %s" % (name, detail))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


print("root:", ROOT)
print("python:", sys.version.split()[0])
ck("python >= 3.8", sys.version_info >= (3, 8), sys.version.split()[0])

# --- 1. file hashes -------------------------------------------------------
if not os.path.isfile(SUMS):
    ck("SHA256SUMS present", False, SUMS)
else:
    listed = set()
    mismatch = []
    for line in open(SUMS, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        h, rel = line.split(None, 1)
        rel = rel.strip()
        listed.add(rel)
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            mismatch.append("missing " + rel)
        elif sha(p) != h.lower():
            mismatch.append("hash " + rel)
    ck("SHA256SUMS entries match", not mismatch, "; ".join(mismatch[:5]))
    ck("SHA256SUMS has recovery base",
       any(x.startswith("recovery/") for x in listed), "")
    # unlisted files (excluding sums/pycache) are a packaging warning
    extra = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            rel = os.path.relpath(os.path.join(base, f), ROOT).replace("\\", "/")
            if rel != "SHA256SUMS.txt" and rel not in listed:
                extra.append(rel)
    ck("no unlisted files", not extra, ", ".join(extra[:5]))

# --- 2. patch table ------------------------------------------------------
try:
    edits = json.load(open(PATCH, encoding="utf-8"))["edits"]
    offs = [e[0] for e in edits]
    ck("patch table is 47 edits", len(edits) == 47, str(len(edits)))
    ck("patch offsets unique", len(offs) == len(set(offs)), "")
    ck("PPR 0x4FF77 0x12->0x46",
       [0x4FF77, 0x12, 0x46] in edits, "")
    ck("old GrayOutIf 0x4FF48 absent",
       0x4FF48 not in offs, "")
except Exception as e:
    ck("patch table readable", False, repr(e))

# --- 3. kitlib constants -------------------------------------------------
sys.path.insert(0, TOOLS)
try:
    import kitlib
    ck("DEFAULT_KEYS offsets",
       kitlib.DEFAULT_KEYS == {
           "above4g": 0x0A49, "csm": 0x1326, "cfg_lock": 0x0721,
           "prochot": 0x0758, "quick_boot": 0x0019,
           "multi_monitor": 0x135C},
       str(kitlib.DEFAULT_KEYS))
    ck("identity names present",
       all(kitlib.MODEL_NAMES) and all(kitlib.SERIAL_NAMES) and
       all(kitlib.UUID_NAMES) and kitlib.SERIALNUM_NAME == "SerialNUM", "")
except Exception as e:
    ck("kitlib import", False, repr(e))

# --- 4. platform parser --------------------------------------------------
try:
    img = bytearray(0x1000000)
    img[0x10:0x14] = bytes.fromhex("5aa5f00f")
    img[0x100:0x10C] = b"M1UKT79A1.79"
    ck("platform 79A", kitlib.platform(img)[0] == "nec8-79a", kitlib.platform(img)[0])
    img2 = bytearray(0x1000000)
    img2[0x10:0x14] = bytes.fromhex("5aa5f00f")
    img2[0x100:0x108] = b"M1UKT77A"
    ck("platform 77A rejected", kitlib.platform(img2)[0] == "nec8-77a", kitlib.platform(img2)[0])
    ck("platform unknown without descriptor",
       kitlib.platform(bytearray(0x1000000))[0] == "unknown", "")
except Exception as e:
    ck("platform parser", False, repr(e))

# --- 5. UUID endianness --------------------------------------------------
try:
    u = _uuid.UUID("12345678-1234-5678-9abc-def012345678")
    ck("UUID bytes_le round-trip",
       _uuid.UUID(bytes_le=u.bytes_le) == u, "")
except Exception as e:
    ck("UUID round-trip", False, repr(e))

# --- 6. required docs ----------------------------------------------------
for rel in ("SKILL.md", "PREFLIGHT.md", "references/PLATFORM.md",
            "references/FIELDS.md", "references/TEST_PLAN.md",
            "recovery/README.md", "scripts/bioskit.py"):
    ck("present " + rel, os.path.isfile(os.path.join(ROOT, rel)), "")

# --- report --------------------------------------------------------------
print()
for name, ok, detail in checks:
    print("  %-42s %s %s" % (name, "PASS" if ok else "FAIL", "" if ok else detail))
print("\n%d checks, %d failed" % (len(checks), len(problems)))
if problems:
    print("\n! PREFLIGHT FAILED - do not use this package; report the failures.")
    sys.exit(1)
print("\nPREFLIGHT OK - package intact. Next: read PREFLIGHT.md, then plan the user's dump.")
