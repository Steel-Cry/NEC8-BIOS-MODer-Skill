#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Set the SMBIOS identity in a 16 MiB image, addressing records by name.

LEGACY / REFUSED BY DEFAULT.  This is the pre-v31 code path: values are
NUL-padded into the slot (unequal length), DmiVar0100010400 is not written and
SerialNUM is not kept in sync.  Use ``python scripts/bioskit.py identity``
instead; the flag --i-know-it-breaks-invariants only exists for hash replay.

Records are located by their variable name (a structural field), not by matching
the previous value, so this works on any image regardless of what identity it
currently carries.

    python patch_identity.py in.bin out.bin \
        --model PC-888NEC888 --serial PC-888NEC88800000000 --family MATE

Slot widths (payload lengths) are taken from the records themselves; shorter
values are NUL-padded, longer ones are rejected.
"""
import argparse
import hashlib
import struct
import sys

NVAR = "NVAR"

# record name -> logical field
FIELDS = {
    "DmiVar0100010500": "model",
    "DmiVar0100010700": "sku",
    "DmiVar0100011a00": "family",
    "DmiVar0100011900": "serial",
    "DmiVar0b00220000": "serial",
    "DmiVar0200020700": "serial_alt",
}


def parse_at(buf, p):
    if buf[p:p + 4] != b"NVAR":
        return None
    size = struct.unpack_from("<H", buf, p + 4)[0]
    if not (12 <= size <= 0x20000):
        return None
    for noff in (p + 11, p + 10):
        raw = bytes(buf[noff:noff + 48]).split(b"\x00")[0]
        if not raw or len(raw) < 2:
            continue
        try:
            name = raw.decode("ascii")
        except Exception:
            continue
        if not all(32 <= ord(c) < 127 for c in name):
            continue
        doff = noff + len(raw) + 1
        plen = size - (doff - p)
        if 0 <= plen and p + size <= len(buf):
            return name, doff, plen, size
    return None


def walk(buf, lo, hi):
    p = lo
    while p + 12 < hi:
        r = parse_at(buf, p)
        if r is None:
            p += 1
            continue
        yield p, *r
        p += r[3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--model")
    ap.add_argument("--serial")
    ap.add_argument("--family")
    ap.add_argument("--sku")
    ap.add_argument("--i-know-it-breaks-invariants", action="store_true",
                    help="required: this legacy script NUL-pads (unequal length), "
                         "skips DmiVar0100010400 and does not keep SerialNUM in sync")
    a = ap.parse_args()

    if not a.i_know_it_breaks_invariants:
        sys.exit("patch_identity.py is LEGACY and is refused by default: it writes "
                 "NUL-padded (unequal-length) values, skips DmiVar0100010400 and does "
                 "not update SerialNUM, so it can break the identity invariants.\n"
                 "Use `python scripts/bioskit.py identity in.bin out.bin ...` instead.\n"
                 "Pass --i-know-it-breaks-invariants only to reproduce an old workflow.")

    data = bytearray(open(a.image, "rb").read())
    if len(data) != 0x1000000:
        sys.exit("expected a 16 MiB image")

    wanted = {"model": a.model, "serial": a.serial, "serial_alt": a.serial,
              "family": a.family, "sku": a.sku}
    found = {k: 0 for k in wanted}

    for lo, hi in ((0x400078, 0x450000), (0x450078, 0x4A0000)):
        for p, name, doff, plen, size in walk(data, lo, hi):
            key = FIELDS.get(name)
            if key is None or wanted[key] is None:
                continue
            raw = wanted[key].encode()
            if len(raw) > plen:
                sys.exit("%s: value longer than the %d-byte slot" % (name, plen))
            data[doff:doff + plen] = raw + b"\x00" * (plen - len(raw))
            found[key] += 1
            print("  %-22s slot %2d B  -> %s" % (name, plen, wanted[key]))

    out = bytes(data)
    open(a.out, "wb").write(out)
    print("written:", a.out)
    print("sha256 :", hashlib.sha256(out).hexdigest())
    missing = [k for k, v in found.items() if wanted[k] and v == 0]
    if missing:
        print("  ! no record found for: %s" % ", ".join(missing), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
