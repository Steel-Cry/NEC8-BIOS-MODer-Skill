#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild a full SPI image: patch GbE MAC + patch IFR inside the compressed DXE FV.

    python build_image.py stock.bin out.bin --mac E8:6A:64:D1:CA:17 --unlock-language

How the rebuild works
---------------------
The DXE drivers live in one large FFS file whose body is a single
GUID_DEFINED (LZMA) section. To change one byte inside it, the whole
~17 MB volume must be decompressed, patched, recompressed, and the FFS
file header rebuilt with the new (3-byte) size. Files that follow it in
the same firmware volume are shifted, and the volume's trailing 0xFF
padding absorbs the difference.
"""

import argparse
import hashlib
import lzma
import os
import struct
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffsdiff

BIG_GUID = "9e21fd93-9c72-4c15-8c4b-e77f1db2d792"
SETUP_GUID = "899407d7-99fe-43d8-9a21-79ec328cac21"
LANG_PATCHES = (
    (0x3690C, 0x12),   # EqIdVal(0xF41,0xFFFF)  -> False   (orphan "Main" form 0x2711)
    (0x36AB2, 0x14),   # EqIdValList(0xE0F,[...]) -> False  (guards "Language" in the real Main)
    (0x36AC6, 0x12),   # EqIdVal(0xF41,0xFFFF)  -> False   (same block)
)
EQ_ID_VAL = 0x12
FALSE_OP = 0x47
FV3_END = 0xC00000                          # end of the volume holding the big file
LZMA_PROPS = dict(lc=3, lp=0, pb=2, dict_size=16 << 20)


def find_record(idx, order, guid, depth=None):
    for k in order:
        if depth is not None and len(k) - 1 != depth:
            continue
        for r in idx[k]:
            if r["guid"] == guid:
                return r
    return None


def lzma_compress(data):
    filters = [{"id": lzma.FILTER_LZMA1, "lc": LZMA_PROPS["lc"],
                "lp": LZMA_PROPS["lp"], "pb": LZMA_PROPS["pb"],
                "dict_size": LZMA_PROPS["dict_size"]}]
    blob = lzma.compress(data, format=lzma.FORMAT_ALONE, filters=filters)
    # make the 8-byte "uncompressed size" field explicit and correct
    blob = bytearray(blob)
    blob[5:13] = struct.pack("<Q", len(data))
    return bytes(blob)


def build(base_path, out_path, mac, unlock_language, setup_json=None):
    img = bytearray(open(base_path, "rb").read())
    print("base : %s  %d bytes" % (base_path, len(img)))
    original = bytes(img)

    # ---- 1. MAC ------------------------------------------------------
    # GbE carries a MAC at 0x1000 and a second copy at 0x2000.  The NIC reads
    # 0x1000; 0x2000 is mirrored only when that block still holds data.  On
    # several 79A units 0x2000..0x3000 is fully erased and writing into it
    # creates a needless non-NVRAM difference (same rule as kitlib).
    if mac:
        try:
            m = bytes(int(x, 16) for x in mac.replace("-", ":").split(":"))
        except ValueError:
            print("MAC is not hexadecimal: %r" % mac, file=sys.stderr)
            return 10
        if len(m) != 6:
            print("MAC must be 6 bytes: %r" % mac, file=sys.stderr)
            return 10
        print("MAC  : %s -> %s (GbE @0x1000)" % (
            ":".join("%02X" % b for b in img[0x1000:0x1006]),
            ":".join("%02X" % b for b in m)))
        img[0x1000:0x1006] = m
        if any(b != 0xFF for b in img[0x2000:0x3000]):
            print("MAC  : mirroring the same value to 0x2000")
            img[0x2000:0x2006] = m
        else:
            print("MAC  : 0x2000 block is erased; not mirrored")

    # ---- 2. locate the compressed DXE volume -------------------------
    idx, order = ffsdiff.walk(bytes(img))
    rec = find_record(idx, order, BIG_GUID, depth=0)
    if rec is None:
        print("compressed DXE file not found", file=sys.stderr)
        return 2
    ffs_off, ffs_size = rec["offset"], rec["size"]
    print("DXE  : FFS @0x%06X size=%d" % (ffs_off, ffs_size))

    body = bytes(img)[ffs_off + rec["header_size"]:ffs_off + ffs_size]
    secs = list(ffsdiff.iter_sections(body))
    if len(secs) != 1 or secs[0]["type"] != 0x02:
        print("unexpected section layout: %s" % [(hex(s["type"]), s["size"]) for s in secs],
              file=sys.stderr)
        return 3
    vol = ffsdiff.decompress_section(secs[0])
    print("     : decompressed %d bytes (sha %s)" % (len(vol), hashlib.sha256(vol).hexdigest()[:12]))

    patched = bytearray(vol)
    if setup_json or unlock_language:
        vidx, vorder = ffsdiff.walk(bytes(patched))
        srec = find_record(vidx, vorder, SETUP_GUID)
        if srec is None:
            print("Setup module not found in volume", file=sys.stderr)
            return 4
        pe_abs = None
        for s in ffsdiff.iter_sections(srec["body"]):
            if s["type"] in (0x04, 0x10):
                pe_abs = srec["offset"] + srec["header_size"] + s["offset"] + 4
                break
        if pe_abs is None:
            print("PE32 section not found", file=sys.stderr)
            return 5
        print("     : Setup PE32 at volume offset 0x%X" % pe_abs)

        if setup_json:
            import json
            doc = json.load(open(setup_json, encoding="utf-8"))
            n = 0
            for off, old, new in doc["edits"]:
                cur = patched[pe_abs + off]
                if cur != old:
                    print("json edit 0x%X expected 0x%02X, found 0x%02X" % (off, old, cur),
                          file=sys.stderr)
                    return 9
                patched[pe_abs + off] = new
                n += 1
            print("UNLOCK: applied %d edits from %s" % (n, setup_json))

        if unlock_language:
            for off, expect in LANG_PATCHES:
                cur = patched[pe_abs + off]
                if cur != expect:
                    print("offset 0x%X expected 0x%02X, found 0x%02X" % (off, expect, cur),
                          file=sys.stderr)
                    return 6
                patched[pe_abs + off] = FALSE_OP
                print("LANG : Setup PE32 +0x%X  0x%02X -> 0x47" % (off, expect))
    else:
        print("     : Setup module untouched")

    # ---- 3. recompress and rebuild the FFS file ----------------------
    blob = lzma_compress(bytes(patched))
    orig_hdr = bytes(img[ffs_off:ffs_off + 24])
    print("     : recompressed to %d bytes (was %d, delta %+d)" % (
        len(blob), secs[0]["size"] - 24, len(blob) - (secs[0]["size"] - 24)))

    sec = bytearray(24)
    sec_size = 24 + len(blob)
    sec[0:3] = sec_size.to_bytes(3, "little")
    sec[3] = 0x02
    sec[4:20] = bytes.fromhex("98584eee143959429d6edc7bd79403cf")  # LZMA GUID section
    sec[20:22] = struct.pack("<H", 0x18)
    sec[22:24] = struct.pack("<H", 0x0001)
    section = bytes(sec) + blob
    # No section padding: the vendor images declare section size == file size - 24

    ffs = bytearray(24)
    ffs[0:16] = uuid.UUID(BIG_GUID).bytes_le
    ffs[0x10] = 0
    ffs[0x11] = orig_hdr[0x11]
    ffs[0x12] = orig_hdr[0x12]            # FV_IMAGE (0x0B) -- must not become DRIVER
    ffs[0x13] = orig_hdr[0x13]
    ffs[0x14:0x17] = (24 + len(section)).to_bytes(3, "little")
    ffs[0x17] = orig_hdr[0x17]
    # This firmware keeps the 24-byte header byte-sum at a constant value
    # (0xA2 here); the checksum byte must restore that constant after the
    # size field changes.  Derive it from the reference header.
    target = sum(orig_hdr) & 0xFF
    ffs[0x10] = (target - (sum(ffs) & 0xFF)) & 0xFF
    ffs = bytearray(bytes(ffs) + section)

    # ---- 4. splice, shifting the rest of the volume ------------------
    tail_start = (ffs_off + ffs_size + 7) & ~7   # next file starts 8-byte aligned
    tail = bytes(img[tail_start:FV3_END]).rstrip(b"\xff")
    region = bytes(ffs)
    pad = (-(ffs_off + len(region))) % 8      # FFS files are 8-byte aligned
    region += b"\xff" * pad + tail
    room = FV3_END - ffs_off
    if len(region) > room:
        print("not enough room: need %d, have %d" % (len(region), room), file=sys.stderr)
        return 7
    out = bytes(img[:ffs_off]) + region + b"\xff" * (room - len(region)) + bytes(img[FV3_END:])
    if len(out) != len(img):
        print("size changed!", file=sys.stderr)
        return 8
    open(out_path, "wb").write(out)
    print("written: %s  sha256=%s" % (out_path, hashlib.sha256(out).hexdigest()))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("out")
    ap.add_argument("--mac")
    ap.add_argument("--unlock-language", action="store_true")
    ap.add_argument("--setup-json", help="apply a patch/setup_*.json edit list to the Setup PE32")
    a = ap.parse_args()
    return build(a.base, a.out, a.mac, a.unlock_language, a.setup_json)


if __name__ == "__main__":
    sys.exit(main())
