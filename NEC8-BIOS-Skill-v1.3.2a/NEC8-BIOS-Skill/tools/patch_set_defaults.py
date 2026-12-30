#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset every live `Setup` variable record in NVRAM to the firmware's defaults.

LEGACY CLI / REFUSED BY DEFAULT.  Copying StdDefaults over the live Setup is the
first-boot write this firmware overwrites, and this script does not update
LastCheckSum.  The module is still imported by kitlib for its record parser
(parse_at / walk_records); only the command-line path is gated.

The store keeps a `StdDefaults` container whose payload is a nested NVAR store
holding a pristine `Setup` record.  We copy that payload over every live
`Setup` record, so whichever record wins the log holds factory defaults.

Record layout (empirical):

    +0   "NVAR"
    +4   total record length (u16, *including* this header)
    +6   ff ff ff <attr>
    +10/+11 name
    then the payload; its length is `total - (payload_offset - record_offset)`

The u16 is a TOTAL length, not a payload length.  Treating it as a payload
length overruns every record by its header size and corrupts the next record's
"NVAR" signature - and, because the reader then desynchronises, silently skips
about half of the store.

    python patch_set_defaults.py in.bin out.bin
    python patch_set_defaults.py in.bin out.bin --legacy   # no-op, for hash replay
"""

import argparse
import hashlib
import struct
import sys

sys.path.insert(0, __file__.rsplit("\\", 1)[0])
import ffsdiff

NVAR_GUID = "cef5b9a3-476d-497f-9fdc-e98143e0422c"


def parse_at(buf, p):
    """Return (name, payload_off, payload_len, total_len) for a record at p."""
    if buf[p:p + 4] != b"NVAR":
        return None
    size = struct.unpack_from("<H", buf, p + 4)[0]
    if not (12 <= size <= 0x20000):
        return None
    for noff in (p + 11, p + 10):
        raw = bytes(buf[noff:noff + 64]).split(b"\x00")[0]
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
        if plen < 0 or p + size > len(buf):
            continue
        return name, doff, plen, size
    return None


def walk_records(body):
    """Yield top-level records, stepping over StdDefaults' nested payload."""
    p = 0
    while p + 12 < len(body):
        r = parse_at(body, p)
        if r is None:
            p += 1
            continue
        name, doff, plen, size = r
        yield p, name, doff, plen, size
        p += size


def defaults_payload(body):
    """Payload of the nested `Setup` record inside the StdDefaults container."""
    for p, name, doff, plen, size in walk_records(body):
        if name != "StdDefaults":
            continue
        nested = body[doff:doff + plen]
        q = 0
        while q + 12 < len(nested):
            r = parse_at(nested, q)
            if r is None:
                q += 1
                continue
            nname, ndoff, nplen, nsize = r
            if nname == "Setup":
                return nested[ndoff:ndoff + nplen]
            q += nsize
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--legacy", action="store_true",
                    help="reproduce the historical behaviour (a no-op on the "
                         "release input); used for hash replay only")
    ap.add_argument("--i-know-it-breaks-invariants", action="store_true",
                    help="required: this CLI copies StdDefaults over every live Setup "
                         "and does not update LastCheckSum")
    a = ap.parse_args()

    if not a.i_know_it_breaks_invariants:
        sys.exit("patch_set_defaults.py CLI is LEGACY and refused by default: it "
                 "overwrites live Setup with StdDefaults and does not update "
                 "LastCheckSum - exactly the first-boot write that is disabled on "
                 "this firmware.\nRead values with `bioskit.py defaults <img> --show`; "
                 "set CSM / Above 4G / CFG Lock in BIOS after flashing.")

    data = bytearray(open(a.image, "rb").read())
    if a.legacy:
        # The historical implementation was a no-op on the release input;
        # writing the input unchanged reproduces the published bytes.
        open(a.out, "wb").write(bytes(data))
        print("legacy: defaults reset skipped")
        return 0

    idx, order = ffsdiff.walk(bytes(data))
    targets = [r for k in order for r in idx[k] if r["guid"] == NVAR_GUID]

    done = 0
    for r in targets:
        body = bytes(data[r["offset"] + r["header_size"]:])
        dflt = defaults_payload(body)
        if dflt is None:
            continue
        for p, name, doff, plen, size in walk_records(body):
            if name != "Setup" or plen != len(dflt):
                continue
            abs_off = r["offset"] + r["header_size"] + doff
            data[abs_off:abs_off + plen] = dflt
            done += 1
            print("  reset Setup @0x%06X (%d bytes)" % (abs_off, plen))

    if not done:
        print("no live Setup record reset", file=sys.stderr)
        return 2

    out = bytes(data)
    open(a.out, "wb").write(out)
    print("copy count:", done)
    print("written:", a.out)
    print("sha256:", hashlib.sha256(out).hexdigest())

    # verify: every live Setup record must now equal the defaults payload
    bad = 0
    idx2, order2 = ffsdiff.walk(out)
    for r in [x for k in order2 for x in idx2[k] if x["guid"] == NVAR_GUID]:
        body = out[r["offset"] + r["header_size"]:]
        dflt = defaults_payload(body)
        for p, name, doff, plen, size in walk_records(body):
            if name != "Setup":
                continue
            if dflt is None or body[doff:doff + plen] != dflt:
                bad += 1
                print("  ! Setup @0x%06X still differs from defaults"
                      % (r["offset"] + r["header_size"] + doff))
    print("live Setup records verified:", "all default" if not bad else "%d bad" % bad)
    return 0 if not bad else 3


if __name__ == "__main__":
    sys.exit(main())
