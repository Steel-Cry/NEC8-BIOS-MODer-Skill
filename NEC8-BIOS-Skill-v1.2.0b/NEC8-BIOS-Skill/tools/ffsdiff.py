#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ffsdiff.py -- module-level differ for UEFI firmware images (FV / FFS / sections).

Pure stdlib (struct, hashlib, json, uuid). No UEFITool required.

What it does
------------
1. Scans a full SPI dump (or a BIOS-region extract) for firmware volumes.
2. Walks every FFS file inside each volume and indexes it by
   (volume GUID, file GUID, ordinal) together with type/size/SHA-256.
3. Matches two images and reports: SAME / CHANGED / ONLY_IN_A / ONLY_IN_B.
4. For CHANGED files it reports the byte ranges that differ, so the patch
   site can be located without eyeballing the whole module.
5. Can dump a single module body, ready to be fed to IFR Extractor / HxD.
   IFRExtractor download/usage: BIOS-Skill-Forge references/IFR.md; not bundled in this package.

Usage
-----
    python ffsdiff.py A.bin B.bin
    python ffsdiff.py A.bin B.bin --json changes.json
    python ffsdiff.py A.bin --list
    python ffsdiff.py A.bin --extract 899407d7-99fe-43d8-9a21-79ec328cac21 -o setup.bin
    python ffsdiff.py A.bin --extract-pe32 899407d7-99fe-43d8-9a21-79ec328cac21 -o setup.pe32
    python ffsdiff.py A.bin B.bin --max-ranges 8 --verbose
"""

import argparse
import hashlib
import json
import lzma
import struct
import sys
import uuid

FVH_SIG = b"_FVH"

FILE_TYPES = {
    0x00: "ALL", 0x01: "RAW", 0x02: "FREEFORM", 0x03: "SECURITY_CORE",
    0x04: "PEI_CORE", 0x05: "DXE_CORE", 0x06: "PEIM", 0x07: "DRIVER",
    0x08: "COMBINED_PEIM_DRIVER", 0x09: "APPLICATION", 0x0A: "SMM",
    0x0B: "FV_IMAGE", 0x0C: "COMBINED_SMM_DXE", 0x0D: "SMM_CORE",
    0x0E: "MM_STANDALONE", 0x0F: "MM_CORE_STANDALONE",
}

SECTION_TYPES = {
    0x01: "COMPRESSION", 0x02: "GUID_DEFINED", 0x03: "DISPOSABLE",
    0x04: "PE32", 0x05: "PIC", 0x06: "TE", 0x07: "DXE_DEPEX",
    0x08: "VERSION", 0x09: "UI", 0x0A: "COMPATIBILITY16",
    0x0B: "FV_IMAGE", 0x0C: "FREEFORM_SUBTYPE_GUID", 0x0D: "RAW",
    0x0E: "PEI_DEPEX", 0x0F: "SMM_DEPEX",
}

# GUIDs worth naming on sight (lower-case canonical form).
KNOWN_FILES = {
    "899407d7-99fe-43d8-9a21-79ec328cac21": "Setup",
    "b1da0adf-4f77-4070-a88e-bffe1c60529a": "AMITSE",
    "fe612b72-203c-47b1-8560-a66d946eb371": "AMITSE/SetupData",
    "ec87d643-eba4-4bb5-a1e5-3f3e36b20da9": "SetupBrowse",
    "c9a1f1c1-7b1e-4a3c-9a31-0e3f4b2a9c77": "",
    "6b1e1e35-1e4b-4e0a-9d4a-5c0e5a4b3f2d": "",
}

# Modules whose modification usually explains an unlocked setup menu.
MENU_HINT_GUIDS = {
    "899407d7-99fe-43d8-9a21-79ec328cac21",
    "b1da0adf-4f77-4070-a88e-bffe1c60529a",
    "fe612b72-203c-47b1-8560-a66d946eb371",
    "ec87d643-eba4-4bb5-a1e5-3f3e36b20da9",
}


def u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def u24(b, o):
    return b[o] | (b[o + 1] << 8) | (b[o + 2] << 16)


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def u64(b, o):
    return struct.unpack_from("<Q", b, o)[0]


def guid_str(raw):
    try:
        return str(uuid.UUID(bytes_le=bytes(raw))).lower()
    except Exception:
        return raw.hex()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def find_volumes(data):
    """Return top-level FVs as dicts, sorted by offset."""
    vols = []
    pos = 0
    while True:
        pos = data.find(FVH_SIG, pos)
        if pos < 0:
            break
        start = pos - 0x28
        if start < 0:
            pos += 1
            continue
        try:
            fv_len = u64(data, start + 0x20)
            hdr_len = u16(data, start + 0x30)
            block_map = data[start + 0x38:start + hdr_len]
        except Exception:
            pos += 1
            continue
        ok = (
            hdr_len >= 0x38
            and hdr_len <= 0x1000
            and fv_len > hdr_len
            and start + fv_len <= len(data)
            and len(block_map) >= 16
            and data[start + 0x37] in (1, 2)
        )
        # Last block-map entry must be the 0/0 terminator.
        if ok:
            ok = block_map[-8:] == b"\x00" * 8
        if ok:
            vols.append({
                "offset": start,
                "length": fv_len,
                "guid": guid_str(data[start + 0x10:start + 0x20]),
                "header_len": hdr_len,
            })
        pos += 1

    vols.sort(key=lambda v: v["offset"])
    # Drop volumes nested inside another volume's payload.
    top = []
    for v in vols:
        inside = any(
            o is not v
            and o["offset"] <= v["offset"]
            and v["offset"] + v["length"] <= o["offset"] + o["length"]
            for o in vols
        )
        if not inside:
            top.append(v)
    return top


def _parse_file_header(data, pos, end):
    """Validate an FFS file header at pos; return (type, attr, size, hdr) or None."""
    if pos + 24 > end:
        return None
    if data[pos:pos + 16] == b"\xff" * 16:
        return None
    ftype = data[pos + 0x12]
    if not (0x01 <= ftype <= 0x0F or 0xF0 <= ftype <= 0xFF):
        return None
    attr = data[pos + 0x13]
    size = u24(data, pos + 0x14)
    hdr = 24
    if attr & 0x01 and pos + 32 <= end:
        ext = u64(data, pos + 0x18)
        if 0x20 <= ext <= end - pos:
            size, hdr = ext, 32
    if size < hdr or pos + size > end:
        return None
    return ftype, attr, size, hdr


def iter_files(data, vol):
    """Yield FFS file records inside one volume.

    Handles erased (0xFF) slots and free space between files: instead of
    stopping at the first unparsable slot, it advances by one alignment unit
    until a valid header chain resumes.
    """
    start = vol["offset"] + vol["header_len"]
    end = vol["offset"] + vol["length"]
    pos = start
    while pos + 24 <= end:
        # Fast-forward over long erased runs in 4 KiB chunks.
        if data[pos:pos + 8] == b"\xff" * 8:
            chunk = data[pos:pos + 0x1000]
            if chunk == b"\xff" * len(chunk):
                pos += len(chunk) - (len(chunk) % 8)
                continue
            pos += 8
            continue
        parsed = _parse_file_header(data, pos, end)
        if parsed is None:
            pos += 8
            continue
        ftype, attr, size, hdr = parsed
        body = data[pos + hdr:pos + size]
        yield {
            "offset": pos,
            "header_size": hdr,
            "header": data[pos:pos + hdr],
            "size": size,
            "guid": guid_str(data[pos:pos + 16]),
            "type": ftype,
            "type_name": FILE_TYPES.get(ftype, "0x%02X" % ftype),
            "attr": attr,
            "body": body,
            "sha": sha(body),
        }
        pos = (pos + size + 7) & ~7


def extract_fv_image(blob, depth=0):
    """Return the firmware volume embedded in a file body, decompressing if needed."""
    if depth > 3 or len(blob) < 64:
        return None
    p = blob.find(b"_FVH", 0, min(len(blob), 0x1000))
    if p >= 0x28:
        start = p - 0x28
        try:
            fl = u64(blob, start + 0x20)
        except Exception:
            fl = 0
        if 0x100 <= fl <= len(blob) - start:
            return blob[start:start + fl]
    for sec in iter_sections(blob):
        if sec["type"] == 0x0B:
            return sec["body"]
        if sec["type"] in (0x01, 0x02):
            try:
                inner = decompress_section(sec)
            except UnsupportedSection:
                continue
            got = extract_fv_image(inner, depth + 1)
            if got:
                return got
    return None


def _walk_image(data, prefix, depth, index, order):
    for vi, vol in enumerate(find_volumes(data)):
        seen = {}
        for rec in iter_files(data, vol):
            n = seen.get(rec["guid"], 0)
            seen[rec["guid"]] = n + 1
            key = prefix + ((vol["guid"], rec["guid"], n),)
            rec["volume_guid"] = vol["guid"]
            rec["volume_index"] = vi
            rec["depth"] = depth
            rec["key"] = key
            index.setdefault(key, []).append(rec)
            order.append(key)
            if depth < 3 and rec["size"] >= 256:
                nested = extract_fv_image(rec["body"])
                if nested:
                    _walk_image(nested, key, depth + 1, index, order)


def walk(data):
    """Index every file (recursively into embedded FV images).

    key = ((fv_guid, file_guid, ordinal), ...) -- one element per nesting level.
    """
    index, order = {}, []
    _walk_image(data, (), 0, index, order)
    return index, order


def diff_ranges(a, b, limit=0):
    """Byte ranges where two byte strings differ (pairs merged if adjacent)."""
    n = min(len(a), len(b))
    ranges = []
    i = 0
    while i < n:
        if a[i] != b[i]:
            j = i
            while j + 1 < n and a[j + 1] != b[j + 1]:
                j += 1
            if ranges and ranges[-1][1] == i:
                ranges[-1] = (ranges[-1][0], j)
            else:
                ranges.append((i, j))
            if limit and len(ranges) >= limit:
                break
            i = j + 1
        else:
            i += 1
    return ranges


LZMA_SECTION_GUID = bytes.fromhex("98584eee143959429d6edc7bd79403cf")


class UnsupportedSection(Exception):
    pass


def iter_sections(blob):
    """Walk section headers inside an FFS file body / decompressed section."""
    pos = 0
    n = len(blob)
    while pos + 4 <= n:
        size = u24(blob, pos)
        stype = blob[pos + 3]
        hdr = 4
        if size == 0xFFFFFF and pos + 8 <= n:
            size = u32(blob, pos + 4)
            hdr = 8
        if size < hdr or pos + size > n:
            return
        yield {"type": stype, "offset": pos, "size": size,
               "body": blob[pos + hdr:pos + size]}
        pos += (size + 3) & ~3


def _lzma_filter(props):
    pb = props[0] // 45
    rem = props[0] % 45
    lp = rem // 9
    lc = rem % 9
    return {"id": lzma.FILTER_LZMA1, "lc": lc, "lp": lp, "pb": pb,
            "dict_size": int.from_bytes(props[1:5], "little")}


def _lzma_decompress(data):
    """Decode a UEFI LZMA blob: .lzma container, or props+size+raw stream."""
    try:
        return lzma.decompress(data, format=lzma.FORMAT_ALONE)
    except Exception:
        pass
    for skip in (13, 5):
        try:
            dec = lzma.LZMADecompressor(format=lzma.FORMAT_RAW,
                                        filters=[_lzma_filter(data[:5])])
            return dec.decompress(data[skip:])
        except Exception:
            continue
    raise UnsupportedSection("LZMA decode failed")


def decompress_section(sec):
    body = sec["body"]
    if sec["type"] == 0x01:  # EFI_COMPRESSION_SECTION
        if len(body) < 5:
            raise UnsupportedSection("truncated compression header")
        ulen, ctype, data = u32(body, 0), body[4], body[5:]
        if ctype == 0:
            return data[:ulen]
        if ctype == 2:
            return _lzma_decompress(data)
        raise UnsupportedSection(
            "EFI standard compression (ctype=1) not implemented; use UEFITool")
    if sec["type"] == 0x02:  # EFI_GUID_DEFINED_SECTION
        guid = body[0:16]
        if guid != LZMA_SECTION_GUID:
            raise UnsupportedSection("GUID-defined section %s" % guid_str(guid))
        data_off = u16(body, 16) if len(body) >= 20 else 0
        off = data_off - 4 if 24 <= data_off <= len(body) + 4 else 20
        return _lzma_decompress(body[off:])
    raise UnsupportedSection("section type 0x%02X" % sec["type"])


def find_pe32(blob, depth=0):
    """Return the first PE32 section body, descending through compression."""
    if depth > 8:
        return None
    for sec in iter_sections(blob):
        if sec["type"] in (0x04, 0x10):  # PE32 (EFI standard, and AMI/Insyde 0x10)
            return sec["body"]
        if sec["type"] in (0x01, 0x02):
            try:
                inner = decompress_section(sec)
            except UnsupportedSection as exc:
                print("  ! %s" % exc, file=sys.stderr)
                continue
            got = find_pe32(inner, depth + 1)
            if got:
                return got
    return None


def find_volume_image(blob):
    for sec in iter_sections(blob):
        if sec["type"] == 0x0B:
            return sec["body"]
    return None


def load(path):
    with open(path, "rb") as fh:
        return fh.read()


def name_of(guid):
    return KNOWN_FILES.get(guid) or ""


def cmd_list(path):
    data = load(path)
    vols = find_volumes(data)
    idx, order = walk(data)
    print("image: %s  size=0x%X" % (path, len(data)))
    print("top-level volumes: %d   files (recursive): %d" % (len(vols), len(order)))
    print()
    for key in order:
        for rec in idx[key]:
            ind = "  " * rec["depth"]
            nm = name_of(rec["guid"])
            print("%s@0x%06X %-10s %8d %s%s" % (
                ind, rec["offset"], rec["type_name"], rec["size"],
                rec["guid"], ("  <" + nm + ">") if nm else ""))
    return 0


def _first_with_guid(idx, guid):
    for key, recs in idx.items():
        if key[-1][1] == guid.lower():
            return recs
    return None


def cmd_extract(path, guid, out):
    data = load(path)
    idx, _ = walk(data)
    recs = _first_with_guid(idx, guid)
    if not recs:
        print("guid not found: %s" % guid, file=sys.stderr)
        return 2
    rec = recs[0]
    with open(out, "wb") as fh:
        fh.write(rec["body"])
    print("extracted %s (%s) %d bytes -> %s" % (
        guid, name_of(guid) or rec["type_name"], len(rec["body"]), out))
    return 0


def cmd_extract_ffs(path, guid, out):
    """Write the complete FFS file (header + sections) for one module."""
    data = load(path)
    idx, _ = walk(data)
    recs = _first_with_guid(idx, guid)
    if not recs:
        print("guid not found: %s" % guid, file=sys.stderr)
        return 2
    rec = recs[0]
    blob = rec["header"] + rec["body"]
    blob += b"\x00" * ((8 - len(blob) % 8) % 8)
    with open(out, "wb") as fh:
        fh.write(blob)
    print("extracted FFS %s (%s) %d bytes -> %s" % (
        guid, name_of(guid) or rec["type_name"], len(blob), out))
    return 0


def cmd_extract_pe32(path, guid, out):
    data = load(path)
    idx, _ = walk(data)
    recs = _first_with_guid(idx, guid)
    if not recs:
        print("guid not found: %s" % guid, file=sys.stderr)
        return 2
    for rec in recs:
        pe = find_pe32(rec["body"])
        if pe:
            with open(out, "wb") as fh:
                fh.write(pe)
            print("extracted PE32 of %s (%d bytes) -> %s" % (guid, len(pe), out))
            return 0
    print("no PE32 section found for %s" % guid, file=sys.stderr)
    return 2


def cmd_diff(path_a, path_b, json_out, max_ranges, verbose):
    da, db = load(path_a), load(path_b)
    ia, oa = walk(da)
    ib, ob = walk(db)

    keys = list(oa)
    for k in ob:
        if k not in ia:
            keys.append(k)

    rows = []
    for key in keys:
        ra = ia.get(key, [])
        rb = ib.get(key, [])
        guid = key[-1][1]
        depth = len(key) - 1
        if ra and rb:
            a, b = ra[0], rb[0]
            if a["sha"] == b["sha"] and a["size"] == b["size"]:
                status, ranges = "SAME", []
            else:
                status = "CHANGED"
                ranges = diff_ranges(a["body"], b["body"], limit=max_ranges)
        elif ra:
            status, a, b, ranges = "ONLY_IN_A", ra[0], None, []
        else:
            status, a, b, ranges = "ONLY_IN_B", None, rb[0], []

        ref = a or b
        rows.append({
            "status": status,
            "guid": guid,
            "name": name_of(guid),
            "type": ref["type_name"],
            "depth": depth,
            "size_a": a["size"] if a else None,
            "size_b": b["size"] if b else None,
            "sha_a": a["sha"] if a else None,
            "sha_b": b["sha"] if b else None,
            "ranges": [[x, y] for x, y in ranges],
        })

    # ---- report -------------------------------------------------------
    changed = [r for r in rows if r["status"] != "SAME"]
    print("A: %s (%d bytes)" % (path_a, len(da)))
    print("B: %s (%d bytes)" % (path_b, len(db)))
    print("files: A=%d  B=%d  identical=%d  differing=%d" % (
        len(oa), len(ob), len(rows) - len(changed), len(changed)))
    print()

    if not changed:
        print("No module-level differences. Images are byte-identical at FFS level.")
        return 0

    print("%-10s %-3s %-10s %-38s %-20s %s" % (
        "STATUS", "LVL", "TYPE", "GUID", "NAME", "SIZE"))
    print("-" * 108)
    for r in changed:
        size = r["size_a"] if r["size_a"] is not None else r["size_b"]
        if r["size_a"] is not None and r["size_b"] is not None and r["size_a"] != r["size_b"]:
            size = "%s -> %s" % (r["size_a"], r["size_b"])
        print("%-10s %-3d %-10s %-38s %-20s %s" % (
            r["status"], r["depth"], r["type"], r["guid"],
            (r["name"] or "-")[:20], size))

    print()
    for r in changed:
        if r["status"] != "CHANGED":
            continue
        print("  %s%s" % ("  " * r["depth"], r["guid"]))
        print("    body sha A=%s" % r["sha_a"][:16])
        print("    body sha B=%s" % r["sha_b"][:16])
        for (s, e) in r["ranges"]:
            print("    diff @0x%08X..0x%08X (%d bytes)" % (s, e, e - s + 1))
        if len(r["ranges"]) >= max_ranges:
            print("    (range list truncated at %d)" % max_ranges)
        print()

    hits = [r for r in changed if r["guid"] in MENU_HINT_GUIDS]
    if hits:
        print("HINT: modification touches setup-menu modules (%s)." % ", ".join(
            sorted({(r["name"] or r["guid"]) for r in hits})))
    else:
        print("HINT: no setup-menu module changed; this image differs elsewhere.")

    if json_out:
        with open(json_out, "w", encoding="utf-8") as fh:
            json.dump({"a": path_a, "b": path_b, "rows": rows}, fh, indent=2)
        print("\njson written: %s" % json_out)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="UEFI FV/FFS module differ")
    ap.add_argument("image_a")
    ap.add_argument("image_b", nargs="?")
    ap.add_argument("--list", action="store_true", help="list files in image A")
    ap.add_argument("--extract", metavar="GUID", help="dump one module body (FFS body, sections intact)")
    ap.add_argument("--extract-ffs", metavar="GUID", help="dump the complete FFS file (header + sections)")
    ap.add_argument("--extract-pe32", metavar="GUID", help="dump the PE32 section of one module (IFR Extractor input; see BIOS-Skill-Forge references/IFR.md)")
    ap.add_argument("-o", "--out", default="module.bin")
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--max-ranges", type=int, default=12)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)

    if args.extract_pe32:
        return cmd_extract_pe32(args.image_a, args.extract_pe32, args.out)
    if args.extract_ffs:
        return cmd_extract_ffs(args.image_a, args.extract_ffs, args.out)
    if args.extract:
        return cmd_extract(args.image_a, args.extract, args.out)
    if args.list or not args.image_b:
        return cmd_list(args.image_a)
    return cmd_diff(args.image_a, args.image_b, args.json_out, args.max_ranges, args.verbose)


if __name__ == "__main__":
    sys.exit(main())
