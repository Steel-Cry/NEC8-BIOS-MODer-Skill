# -*- coding: utf-8 -*-
"""Shared NVRAM/Setup helpers for the NEC8 modify-and-hijack kit.

Offsets are absolute within the 16 MiB image. Records are found by scanning
for 'NVAR' (the store log can desync a chained walk), then parsed with
patch_set_defaults.parse_at.
"""
import struct
import uuid as _uuid

import patch_set_defaults as P

STORES = ((0x400078, 0x450000), (0x450078, 0x4A0000))
LO, HI = 0x400000, 0x4A0000

MODEL_NAMES = ("DmiVar0100010400", "DmiVar0100010500")
SERIAL_NAMES = ("DmiVar0100011900", "DmiVar0200020700", "DmiVar0b00220000")
SKU_NAMES = ("DmiVar0100010700",)
FAMILY_NAMES = ("DmiVar0100011a00",)
UUID_NAMES = ("DmiVar0100010800",)
SERIALNUM_NAME = "SerialNUM"

DEFAULT_KEYS = {
    "above4g": 0x0A49,
    "csm": 0x1326,
    "cfg_lock": 0x0721,
    "prochot": 0x0758,
    "quick_boot": 0x0019,
    "multi_monitor": 0x135C,
}
MIN_SETUP_LEN = max(DEFAULT_KEYS.values()) + 1


def _text(raw):
    """Text field: cut at the first NUL, ignore trailing structure bytes."""
    return bytes(raw).split(b"\x00")[0]


def records(img):
    """All NVAR records in both stores, absolute offsets."""
    buf = bytes(img)
    out = []
    p = buf.find(b"NVAR", LO, HI)
    while p >= 0:
        r = P.parse_at(buf, p)
        if r is not None:
            name, doff, plen, size = r
            out.append((p, name, doff, plen, size))
        p = buf.find(b"NVAR", p + 1, HI)
    return out


def store_of(pos):
    return 0x400078 if pos < 0x450000 else 0x450078


def states(img):
    return [(base, img[base + 0x17]) for base, _ in STORES]


def default_ranges(recs=None, img=None):
    recs = recs if recs is not None else records(img)
    return [(d, d + l) for p, n, d, l, s in recs if n == "StdDefaults"]


def is_default(pos, ranges):
    return any(lo <= pos < hi for lo, hi in ranges)


def live_setups(img):
    """Latest top-level Setup per store: [(base, p, doff, plen)]."""
    recs = records(img)
    ranges = default_ranges(recs)
    best = {}
    for p, n, d, l, s in recs:
        if n == "Setup" and l >= MIN_SETUP_LEN and not is_default(p, ranges):
            b = store_of(p)
            if b not in best or p > best[b][1]:
                best[b] = (b, p, d, l)
    return list(best.values())


def stray_setups(img):
    """Top-level Setup records too small to hold the known keys (log residue)."""
    recs = records(img)
    ranges = default_ranges(recs)
    return [(p, l) for p, n, d, l, s in recs
            if n == "Setup" and l < MIN_SETUP_LEN and not is_default(p, ranges)]


def default_setups(img):
    """Every nested Setup inside StdDefaults: [(p, doff, plen)]."""
    recs = records(img)
    ranges = default_ranges(recs)
    return [(p, d, l) for p, n, d, l, s in recs
            if n == "Setup" and is_default(p, ranges)]


def _current_offsets(img):
    """Absolute offsets of the records walk_records treats as current."""
    out = set()
    for base, end in STORES:
        if img[base + 0x18:base + 0x1C] != b"NVAR":
            continue
        body = img[base + 0x18:base + 0x18 + (end - base - 0x18)]
        for p, n, d, l, s in P.walk_records(bytes(body)):
            out.add(base + 0x18 + p)
    return out


def copy_map(img, name=None):
    """Every physical copy of a variable.

    Returns [(name, offset, bank, state, attr, kind, length, value, current, stale)].
    kind='default' for records nested in StdDefaults, else 'live'.
    current=True for the record walk_records (or live_setups for Setup) sees.
    stale=True for a live copy that is not current (old log entries).
    """
    recs = records(img)
    ranges = default_ranges(recs)
    cur = _current_offsets(img)
    setup_live = {p for _b, p, _d, _l in live_setups(img)}
    st = dict(states(img))
    rows = []
    for p, n, d, l, s in recs:
        if name is not None and n != name:
            continue
        base = store_of(p)
        kind = "default" if is_default(p, ranges) else "live"
        if n == "Setup":
            cur_flag = p in setup_live
        else:
            cur_flag = p in cur
        stale = (kind == "live" and not cur_flag and n != "Setup")
        rows.append((n, p, base, st.get(base), img[p + 10], kind, l,
                     _text(img[d:d + l]), cur_flag, stale))
    return rows


def platform(img):
    """Return ('nec8-79a'|'nec8-77a'|'unknown', reason)."""
    if len(img) != 0x1000000:
        return "unknown", "size is %d, need 16 MiB" % len(img)
    if img[0x10:0x14] != bytes.fromhex("5aa5f00f"):
        return "unknown", "no Intel flash descriptor signature at 0x10"
    if b"M1UKT79A1.79" in img:
        return "nec8-79a", "M1UKT79A1.79"
    if b"M1UKT77A" in img:
        return "nec8-77a", "M1UKT77A (upgrade to 79A first)"
    if b"M1UKT" in img:
        return "unknown", "an M1UKT version is present but is not supported by this tool (need 79A)"
    return "unknown", "no M1UKT version string"


def oem_hint(img):
    """Read-only hint for NEC vs Lenovo, from identity records only.

    Observed on a NEC/Mate sample: model/serial records with a "PC-M..."
    prefix and family "MATE".  This is a hint for the AI/human, NOT a
    platform verdict; platform() still decides support, and the human must
    confirm the machine.  Returns (verdict, detail).
    """
    models = set()
    serials = set()
    families = set()
    for p, n, d, l, s in records(img):
        val = _text(img[d:d + l]).strip()
        if n in MODEL_NAMES:
            models.add(val)
        elif n in SERIAL_NAMES:
            serials.add(val)
        elif n in FAMILY_NAMES:
            families.add(val)
    bits = []
    if any(v.upper().startswith(b"PC-M") for v in models):
        bits.append("model starts with PC-M")
    if any(v.upper().startswith(b"PC-M") for v in serials):
        bits.append("serial record starts with PC-M")
    if any(v.upper() == b"MATE" for v in families):
        bits.append("family=MATE")
    if bits:
        return "possibly NEC", "; ".join(bits)
    return "no NEC marker", "PC-M/MATE not seen; this is not proof of Lenovo"


def identity_show(img):
    """[(name, offset, attr, width, value)] for all identity records."""
    out = []
    for nm in MODEL_NAMES + SKU_NAMES + FAMILY_NAMES + SERIAL_NAMES + UUID_NAMES:
        for p, n, d, l, s in records(img):
            if n == nm:
                out.append((n, p, img[p + 10], l, bytes(img[d:d + l])))
    return out


SKU_PLACEHOLDERS = {b"", b"INVALID", b"To be filled by O.E.M."}


def _looks_like_placeholder(cur):
    if cur in SKU_PLACEHOLDERS:
        return True
    return bool(cur) and set(cur) <= {0x38}      # all '8'


def _looks_like_serial(cur, old_serials):
    """True if cur is (a prefix of) a known serial, e.g. a truncated slot."""
    for s in old_serials:
        if cur == s:
            return True
        if len(cur) >= 8 and (s.startswith(cur) or cur.startswith(s)):
            return True
    return False


def _set_named(img, names, value, warnings, guard=None, pad=False,
               only_values=None):
    raw = value.encode()
    done = 0
    for p, n, d, l, s in records(img):
        if n not in names:
            continue
        cur = _text(img[d:d + l])
        if only_values is not None and cur not in only_values:
            continue
        if pad:
            if len(raw) > l:
                warnings.append(
                    "%s @0x%06X: slot %d B, text %d chars, value %d chars; skipped"
                    % (n, p, l, len(cur), len(raw)))
                continue
        elif len(raw) != len(cur):
            warnings.append("%s @0x%06X: dump has %d chars, value has %d "
                            "(equal-length only)" % (n, p, len(cur), len(raw)))
            continue
        if guard is not None:
            if not guard(cur):
                warnings.append(
                    "%s looks real (%r); skipped -- pass --overwrite-mtm "
                    "if this record is the serial on your unit" % (n, cur))
                continue
        if pad:
            img[d:d + l] = raw + b"\x00" * (l - len(raw))
        else:
            img[d:d + len(raw)] = raw
        done += 1
    return done


def _set_serialnum(img, model, serial, warnings, pad=False):
    """SerialNUM = 20-byte model + 23-byte serial.

    Equal-length text only by default; pad=True is the recovery-base bypass
    and rewrites the whole segment (NUL-filling the trailer).
    """
    done = 0
    for p, n, d, l, s in records(img):
        if n != SERIALNUM_NAME:
            continue
        if l != 43:
            warnings.append("%s has %d B, expected 43 (20 model + 23 serial); "
                            "layout unknown, skipped" % (n, l))
            continue
        if model:
            raw = model.encode()
            cur = _text(img[d:d + 20])
            if pad:
                if len(raw) > 20:
                    warnings.append("%s model @0x%06X: field 20 B, text %d chars, "
                                    "value %d chars; not written"
                                    % (n, p, len(cur), len(raw)))
                else:
                    img[d:d + 20] = raw + b"\x00" * (20 - len(raw))
                    done += 1
            elif len(raw) != len(cur):
                warnings.append("SerialNUM model @0x%06X: dump has %d chars, "
                                "value has %d (equal-length only)"
                                % (p, len(cur), len(raw)))
            else:
                img[d:d + len(raw)] = raw
                done += 1
        if serial:
            raw = serial.encode()
            cur = _text(img[d + 20:d + 43])
            if pad:
                if len(raw) > 23:
                    warnings.append("%s serial @0x%06X: field 23 B, text %d chars, "
                                    "value %d chars; not written"
                                    % (n, p, len(cur), len(raw)))
                else:
                    img[d + 20:d + 43] = raw + b"\x00" * (23 - len(raw))
                    done += 1
            elif len(raw) != len(cur):
                warnings.append("SerialNUM serial @0x%06X: dump has %d chars, "
                                "value has %d (equal-length only)"
                                % (p, len(cur), len(raw)))
            else:
                img[d + 20:d + 20 + len(raw)] = raw
                done += 1
    return done


def identity_lengths(img):
    """Text lengths parsed from the dump, per identity field.

    Used as the variables for equal-length replacement: a new value must match
    the parsed length of every record it would touch.
    """
    out = {}

    def add(key, n, d, l):
        out.setdefault(key, set()).add(len(_text(img[d:d + l])))

    serial_sources = serial_reference_values(img)
    source_value = next(iter(serial_sources)) if len(serial_sources) == 1 else None
    for p, n, d, l, s in records(img):
        if n in MODEL_NAMES:
            add("model", n, d, l)
        elif n in SERIAL_NAMES:
            if source_value is not None and _text(img[d:d + l]) == source_value:
                add("serial", n, d, l)
            else:
                add("serial_other", n, d, l)
        elif n in SKU_NAMES:
            add("sku", n, d, l)
            if source_value is not None and _text(img[d:d + l]) == source_value:
                add("serial", n, d, l)
        elif n in FAMILY_NAMES:
            add("family", n, d, l)
        elif n in UUID_NAMES:
            out.setdefault("uuid", set()).add(l)
        elif n == SERIALNUM_NAME and l == 43:
            add("serialnum_model", n, d, 20)
            add("serialnum_serial", n, d + 20, 23)
    return {k: sorted(v) for k, v in sorted(out.items())}


def serial_reference_values(img):
    """Values that the SerialNUM serial segment can be verified against.

    DmiVar0100010700 is the primary serial source when its role hint says it
    is a serial (some units use that slot for an MTM).  Only when no such SKU
    slot exists do we fall back to the legacy SERIAL_NAMES, and then only if
    they all carry one value.  Different SERIAL_NAMES fields are not assumed
    to be copies of one serial.
    """
    sku_values = set()
    for p, n, d, l, s in records(img):
        if n not in SKU_NAMES:
            continue
        val = _text(img[d:d + l])
        if val and role_hint(img, n, val) == "likely serial":
            sku_values.add(val)
    if sku_values:
        return sku_values
    return {_text(img[d:d + l]) for p, n, d, l, s in records(img)
            if n in SERIAL_NAMES and _text(img[d:d + l])}


def serial_source_records(img, include_sku=True):
    """The records that carry the identified SerialNUM serial source."""
    values = serial_reference_values(img)
    if len(values) != 1:
        return []
    value = next(iter(values))
    names = set(SERIAL_NAMES)
    if include_sku:
        names.update(SKU_NAMES)
    return [(p, n, d, l, s) for p, n, d, l, s in records(img)
            if n in names and _text(img[d:d + l]) == value]


def serialnum_issues(img):
    """[(kind, message)] for SerialNUM verification.

    kind='mismatch' is the SerialNUM model/serial segment not matching the
    uniquely identified source.  Those messages alone may be bypassed with
    --allow-serialnum-mismatch after explicit user confirmation.  Source
    record disagreements are 'hard' and are never bypassed by that flag.
    """
    models = {bytes(_text(img[d:d + l])) for p, n, d, l, s in records(img)
              if n in MODEL_NAMES}
    serials = serial_reference_values(img)
    issues = []
    if len(models) > 1:
        issues.append(("hard", "model records disagree: %r" % sorted(models)))
    if len(serials) > 1:
        issues.append(("hard", "serial records disagree: %r" % sorted(serials)))
    want_m = next(iter(models)) if len(models) == 1 else None
    want_s = next(iter(serials)) if len(serials) == 1 else None
    for p, n, d, l, s in records(img):
        if n != SERIALNUM_NAME or l != 43:
            continue
        got_m = bytes(_text(img[d:d + 20]))
        got_s = bytes(_text(img[d + 20:d + 43]))
        if want_m is not None and got_m != want_m:
            issues.append(("mismatch",
                           "SerialNUM @0x%06X model %r != %r" % (p, got_m, want_m)))
        if want_s is not None and got_s != want_s:
            issues.append(("mismatch",
                           "SerialNUM @0x%06X serial %r != %r" % (p, got_s, want_s)))
    return issues


def serialnum_consistency(img):
    """Errors where SerialNUM != (model records) + (identified serial source)."""
    return [message for kind, message in serialnum_issues(img)]


def serialnum_verified(img):
    """True only when every SerialNUM record was actually checkable.

    A complete check needs at least one 43-byte SerialNUM, no skipped
    SerialNUM layout, and one unique model source and serial source.
    """
    entries = serialnum_entries(img)
    if not entries or any(l != 43 for p, l, model, serial in entries):
        return False
    models = {bytes(_text(img[d:d + l])) for p, n, d, l, s in records(img)
              if n in MODEL_NAMES}
    return len(models) == 1 and len(serial_reference_values(img)) == 1


def check_equal_lengths(img, model=None, serial=None, family=None, sku=None,
                        overwrite_mtm=False):
    """Errors for values that are not equal-length replacements.

    Lengths come from the dump itself; nothing is hard-coded.
    """
    errs = []

    def chk(names, value, label):
        raw = value.encode()
        for p, n, d, l, s in records(img):
            if n not in names:
                continue
            old = len(_text(img[d:d + l]))
            if len(raw) != old:
                errs.append("%s %s @0x%06X: dump %d chars, value %d"
                            % (label, n, p, old, len(raw)))

    if model:
        chk(MODEL_NAMES, model, "model")
        for p, n, d, l, s in records(img):
            if n == SERIALNUM_NAME and l == 43:
                old = len(_text(img[d:d + 20]))
                if len(model.encode()) != old:
                    errs.append("model SerialNUM @0x%06X: dump %d chars, value %d"
                                % (p, old, len(model.encode())))
    if serial:
        sources = serial_reference_values(img)
        if not sources:
            errs.append("serial source not found; refusing to guess which fields to write")
        elif len(sources) > 1:
            errs.append("serial source is ambiguous (%d distinct values); "
                        "refusing to guess which fields to write" % len(sources))
        else:
            rows = serial_source_records(img, include_sku=not sku)
            if overwrite_mtm and not sku:
                seen = {row[0] for row in rows}
                rows += [row for row in records(img)
                         if row[1] in SKU_NAMES and row[0] not in seen]
            for p, n, d, l, s in rows:
                old = len(_text(img[d:d + l]))
                if len(serial.encode()) != old:
                    errs.append("serial %s @0x%06X: dump %d chars, value %d"
                                % (n, p, old, len(serial.encode())))
        for p, n, d, l, s in records(img):
            if n == SERIALNUM_NAME and l == 43:
                old = len(_text(img[d + 20:d + 43]))
                if len(serial.encode()) != old:
                    errs.append("serial SerialNUM @0x%06X: dump %d chars, value %d"
                                % (p, old, len(serial.encode())))
    if family:
        chk(FAMILY_NAMES, family, "family")
    if sku:
        chk(SKU_NAMES, sku, "sku")
    return errs


def serialnum_show(img):
    out = []
    for p, n, d, l, s in records(img):
        if n == SERIALNUM_NAME and l >= 43:
            out.append((p,
                        _text(img[d:d + 20]),
                        _text(img[d + 20:d + 43])))
    return out


def serialnum_entries(img):
    """All SerialNUM records with their actual length, for display/audit."""
    out = []
    for p, n, d, l, s in records(img):
        if n != SERIALNUM_NAME:
            continue
        model = _text(img[d:d + 20]) if l >= 20 else b""
        serial = _text(img[d + 20:d + l]) if l > 20 else b""
        out.append((p, l, model, serial))
    return out


def role_hint(img, name, value):
    """Read-only heuristic for DmiVar0100010700: serial vs MTM vs placeholder."""
    if name not in SKU_NAMES:
        return ""
    cur = _text(value)
    if _looks_like_placeholder(cur):
        return "placeholder"
    old_serials = set()
    for p, n, d, l, s in records(img):
        if n in SERIAL_NAMES:
            old_serials.add(_text(img[d:d + l]))
    for p, l, model, old_serial in serialnum_entries(img):
        if old_serial:
            old_serials.add(old_serial)
    models = set()
    for p, n, d, l, s in records(img):
        if n in MODEL_NAMES:
            models.add(_text(img[d:d + l]))
    # Exact matches first: a model that is a prefix of a serial must stay MTM.
    if cur in old_serials:
        return "likely serial"
    if cur in models:
        return "likely MTM"
    if len(cur) >= 7:
        for s in old_serials:
            if s.startswith(cur):
                return "likely serial (truncated)"
        for m in models:
            if m.startswith(cur):
                return "likely MTM (truncated)"
    return "role unknown"


def set_identity(img, model=None, serial=None, family=None, sku=None,
                 uuid_value=None, mac=None, overwrite_mtm=False, pad=False):
    """Patch identity in place; returns (count, warnings).

    pad=True is the recovery-base bypass for unequal lengths (NUL-fills the
    slot); it is not meant for user dumps.
    """
    w = []
    done = 0
    # Serial values BEFORE any write: used by both guards below, so compute
    # once and never from mutated data.
    old_serials = set()
    for p, n, d, l, s in records(img):
        if n in SERIAL_NAMES:
            old_serials.add(_text(img[d:d + l]))
    for p, old_model, old_serial in serialnum_show(img):
        if old_serial:
            old_serials.add(old_serial)
    serial_sources = serial_reference_values(img)

    if sku:
        # On several units 0100010700 IS the serial.  Writing a different SKU
        # there leaves SerialNUM stale, and because the new value no longer
        # looks like a serial, serialnum_consistency() would silently skip the
        # serial segment and still report "consistent" (E4).  Refuse instead of
        # writing an image whose invariant cannot be checked.
        # Exception: when --serial carries the same value, _set_serialnum()
        # rewrites the SerialNUM serial segment below, so nothing goes stale.
        raw = sku.encode()
        synced = bool(serial) and serial.encode() == raw
        for p, n, d, l, s in records(img):
            if n in SKU_NAMES:
                cur = _text(img[d:d + l])
                hint = role_hint(img, n, cur)
                if ((cur in old_serials
                     or hint in ("likely serial", "likely serial (truncated)"))
                        and cur != raw and not synced):
                    raise ValueError(
                        "%s @0x%06X carries the serial %r (exact or truncated prefix) "
                        "on this unit; --sku would leave SerialNUM stale. Use --serial %s instead."
                        % (n, p, cur.decode("ascii", "replace"), sku))

    if model:
        done += _set_named(img, MODEL_NAMES, model, w, pad=pad)
    if serial:
        if not serial_sources:
            raise ValueError("serial source not found; refusing to guess which "
                             "identity fields to write")
        if len(serial_sources) > 1:
            raise ValueError("serial source is ambiguous (%d distinct values); "
                             "refusing to guess which identity fields to write"
                             % len(serial_sources))
        done += _set_named(img, SERIAL_NAMES, serial, w, pad=pad,
                           only_values=serial_sources)
        # On this firmware the Main-page serial is often the 0100010700
        # record; set it too unless an explicit SKU was given.  Do not
        # silently clobber a real MTM/product code: allow placeholders,
        # the old serial values, or an explicit --overwrite-mtm.
        if not sku:
            done += _set_named(
                img, SKU_NAMES, serial, w, pad=pad,
                guard=lambda cur: overwrite_mtm or cur == serial.encode()
                or _looks_like_placeholder(cur)
                or _looks_like_serial(cur, old_serials),
                only_values=None if overwrite_mtm else serial_sources)
    if family:
        done += _set_named(img, FAMILY_NAMES, family, w, pad=pad)
    if sku:
        done += _set_named(img, SKU_NAMES, sku, w, pad=pad)
    if model or serial:
        done += _set_serialnum(img, model, serial, w, pad=pad)
    if uuid_value:
        if uuid_value == "auto":
            u = _uuid.uuid4()
        else:
            u = _uuid.UUID(uuid_value)
        raw = u.bytes_le
        for p, n, d, l, s in records(img):
            if n in UUID_NAMES:
                if l != 16:
                    w.append("%s slot %d B, want 16" % (n, l))
                    continue
                img[d:d + 16] = raw
                done += 1
    if mac:
        if mac == "auto":
            raise ValueError("MAC auto is not supported; generate a value and pass --mac")
        h = mac.replace(":", "").replace("-", "").replace(".", "")
        if len(h) != 12:
            raise ValueError("MAC must be 6 bytes")
        raw = bytes.fromhex(h)
        if raw == b"\x00" * 6 or raw == b"\xff" * 6:
            raise ValueError("MAC must not be zero or broadcast")
        if raw[0] & 0x01:
            raise ValueError("MAC must be unicast (first byte LSB 0)")
        img[0x1000:0x1006] = raw
        done += 1
        # Only mirror into 0x2000 if that block still has data.  On several
        # 79A units the whole 4 KiB is erased and the NIC uses 0x1000 only;
        # writing into the erased block creates a needless NVRAM diff.
        if any(b != 0xFF for b in img[0x2000:0x3000]):
            img[0x2000:0x2006] = raw
            done += 1
    return done, w


def setup_show(img):
    """[(scope, store, offset, values{key:byte})]."""
    out = []
    for base, p, d, l in live_setups(img):
        vals = {k: img[d + o] for k, o in DEFAULT_KEYS.items() if o < l}
        out.append(("now", base, p, vals))
    for p, d, l in default_setups(img):
        vals = {k: img[d + o] for k, o in DEFAULT_KEYS.items() if o < l}
        out.append(("default", 0, p, vals))
    return out


def set_defaults(img, changes, now=False, default=False):
    """changes: {key: 0|1}; writes live and/or StdDefaults Setup."""
    if not now and not default:
        raise ValueError("choose --now and/or --default")
    for k in changes:
        if k not in DEFAULT_KEYS:
            raise ValueError("unknown key %r (choose %s)" % (k, ", ".join(DEFAULT_KEYS)))
    # Above 4GB MMIO is gated by CSM on this firmware.
    if changes.get("above4g") == 1 and changes.get("csm") != 0:
        raise ValueError("Above 4G requires CSM disabled; pass csm=off explicitly")
    targets = []
    if now:
        targets += [("now", base, d, l) for base, p, d, l in live_setups(img)]
    if default:
        targets += [("default", 0, d, l) for p, d, l in default_setups(img)]
    if not targets:
        raise ValueError("no Setup record found")
    before = bytes(img)
    allowed = set()
    for scope, base, d, l in targets:
        for k, v in changes.items():
            o = DEFAULT_KEYS[k]
            if o >= l:
                raise ValueError("%s offset 0x%X outside Setup %d" % (k, o, l))
            img[d + o] = v
            allowed.add(d + o)
    # live Setup is validated by LastCheckSum = 8-bit byte sum of the Setup payload
    if now:
        for scope, base, d, l in targets:
            if scope != "now":
                continue
            s = sum(img[d:d + l]) & 0xFFFF
            found = False
            for pp, nn, dd, ll, ss in records(img):
                if nn == "LastCheckSum" and store_of(pp) == base and ll == 2:
                    img[dd:dd + 2] = s.to_bytes(2, "little")
                    allowed.add(dd)
                    allowed.add(dd + 1)
                    found = True
            if not found:
                raise ValueError("LastCheckSum missing in store 0x%X; refusing raw live write" % base)
    diff = [i for i in range(len(img)) if img[i] != before[i]]
    stray = [i for i in diff if i not in allowed]
    if stray:
        raise ValueError("unexpected bytes changed: %s" % [hex(i) for i in stray[:5]])
    return len(diff)


def verify_readback(built, readback):
    """Compare built image with a programmer readback; ignore NVRAM."""
    problems = []
    if len(built) != len(readback):
        return ["size %d != %d" % (len(built), len(readback))], 0
    outside = [i for i in range(len(built)) if built[i] != readback[i] and not (LO <= i < HI)]
    nv = [i for i in range(len(built)) if built[i] != readback[i] and LO <= i < HI]
    if outside:
        problems.append("%d bytes differ outside NVRAM, first %s"
                        % (len(outside), [hex(i) for i in outside[:8]]))
    return problems, len(nv)
