# -*- coding: utf-8 -*-
"""Language for modify-and-hijack mode: set both template and live PlatformLang.

Evidence (same firmware, hardware-tested cleanbase):
  * the working Chinese image carries live PlatformLang records;
  * do NOT remove live records — the CLI overwrites their payload.
  * `--set` rewrites the StdDefaults template and overwrites the live payload,
    preserving the live record attribute.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_set_defaults as P

STORES = ((0x400078, 0x450000), (0x450078, 0x4A0000))


def _body(data, base, end):
    return data[base + 0x18:base + 0x18 + (end - base - 0x18)]


def set_default_tag(data, tag):
    """Rewrite the PlatformLang inside the StdDefaults container."""
    want = tag.encode()
    done = 0
    for base, end in STORES:
        body = bytearray(_body(data, base, end))
        for p, n, doff, plen, size in P.walk_records(bytes(body)):
            name = n.lstrip("\x00\x01\x02\x03\x04")
            if name != "StdDefaults":
                continue
            nested = bytearray(body[doff:doff + plen])
            for q, nn, qd, qp, qs in P.walk_records(bytes(nested)):
                if nn.lstrip("\x00\x01\x02\x03\x04") == "PlatformLang" and len(want) <= qp:
                    nested[qd:qd + qp] = want + b"\x00" * (qp - len(want))
                    body[doff:doff + plen] = nested
                    done += 1
        if done:
            span = end - base - 0x18
            data[base + 0x18:base + 0x18 + span] = bytes(body)
    return done


def set_live_payload(data, tag, name="PlatformLang"):
    """Overwrite the live payload but keep the record attribute untouched.

    This is the hardware-backed path used by the CLI: the working cleanbase
    carries live PlatformLang records; keep their attr and replace the string.
    """
    want = tag.encode()
    done = 0
    for base, end in STORES:
        if data[base + 0x18:base + 0x1C] != b"NVAR":
            continue
        for p, n, doff, plen, size in P.walk_records(bytes(_body(data, base, end))):
            if n.lstrip("\x00\x01\x02\x03\x04") != name:
                continue
            if len(want) > plen:
                continue
            at = base + 0x18 + doff
            data[at:at + plen] = want + b"\x00" * (plen - len(want))
            done += 1
    return done


def drop_live_records(data, name="PlatformLang"):
    """LEGACY/unused: remove live records so firmware falls back to template.

    The CLI does not call this; the hardware-verified path keeps live records
    and overwrites their payload.  Do not use without a hardware test.
    """
    removed = 0
    for base, end in STORES:
        if data[base + 0x18:base + 0x1C] != b"NVAR":
            continue
        body = bytes(_body(data, base, end))
        keep = bytearray()
        for p, n, doff, plen, size in P.walk_records(body):
            if n.lstrip("\x00\x01\x02\x03\x04") == name:
                removed += 1
                continue
            keep += body[p:p + size]
        if removed:
            span = end - base - 0x18
            data[base + 0x18:base + 0x18 + span] = bytes(keep) + b"\xff" * (span - len(keep))
    return removed


def env_ok(data, tag):
    """The dump must already list the language and skip the first-boot picker."""
    want = tag.encode()
    codes = b""
    skip = None
    for base, end in STORES:
        if data[base + 0x18:base + 0x1C] != b"NVAR":
            continue
        body = _body(data, base, end)
        for p, n, doff, plen, size in P.walk_records(bytes(body)):
            nm = n.lstrip("\x00\x01\x02\x03\x04")
            if nm == "PlatformLastLangCodes":
                codes = bytes(body[doff:doff + plen])
            elif nm == "skip-language-setup":
                skip = bytes(body[doff:doff + plen])
    return (want in codes) and (skip in (None, b"1\x00", b"1"))


def report(data):
    for base, end in STORES:
        if data[base + 0x18:base + 0x1C] != b"NVAR":
            continue
        body = _body(data, base, end)
        live = []
        for p, n, doff, plen, size in P.walk_records(bytes(body)):
            if n.lstrip("\x00\x01\x02\x03\x04") == "PlatformLang":
                val = bytes(body[doff:doff + plen]).split(b"\x00")[0]
                live.append((body[p + 10], val))
        stale = 0
        try:
            import kitlib
            recs = kitlib.records(data)
            ranges = kitlib.default_ranges(recs)
            live_total = sum(1 for p, n, d, l, s in recs
                             if kitlib.store_of(p) == base
                             and n.lstrip("\x00\x01\x02\x03\x04") == "PlatformLang"
                             and not kitlib.is_default(p, ranges))
            stale = max(0, live_total - len(live))
        except Exception:
            stale = 0
        tail = " (stale copies: %d)" % stale if stale else ""
        if live:
            print("store 0x%X  state 0x%02X  live PlatformLang: %s%s" %
                  (base, data[base + 0x17],
                   ", ".join("%s (attr=0x%02X)" % (v.decode("ascii", "replace"), a)
                             for a, v in live), tail))
        else:
            print("store 0x%X  state 0x%02X  live PlatformLang: none%s" %
                  (base, data[base + 0x17], tail))
        for p, n, doff, plen, size in P.walk_records(bytes(body)):
            if n.lstrip("\x00\x01\x02\x03\x04") == "StdDefaults":
                nested = body[doff:doff + plen]
                for q, nn, qd, qp, qs in P.walk_records(bytes(nested)):
                    if nn.lstrip("\x00\x01\x02\x03\x04") == "PlatformLang":
                        print("   template PlatformLang = %r"
                              % bytes(nested[qd:qd + qp]).split(b"\x00")[0])
        print("   language env ready     :", env_ok(data, "zh-cht"))


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--set", metavar="TAG")
    a = ap.parse_args()

    data = bytearray(open(a.image, "rb").read())
    if a.set:
        if not a.out:
            sys.exit("lang.py --set needs an output path; in-place rewriting is "
                     "not allowed: lang.py in.bin out.bin --set zh-cht")
        try:
            same = os.path.samefile(a.image, a.out)
        except OSError:
            same = (os.path.normcase(os.path.realpath(os.path.abspath(a.image))) ==
                    os.path.normcase(os.path.realpath(os.path.abspath(a.out))))
        if same:
            sys.exit("output must differ from input; input is never modified")
        n = set_default_tag(data, a.set)
        live = set_live_payload(data, a.set)
        print("template records written: %d   live payloads updated: %d" % (n, live))
        tmp = a.out + ".bioskit-tmp"
        with open(tmp, "wb") as f:
            f.write(bytes(data))
        os.replace(tmp, a.out)
    report(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
