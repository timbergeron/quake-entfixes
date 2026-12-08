#!/usr/bin/env python3
"""Check the .ent files and build both paks next to this script."""
from pathlib import Path
import re
import struct

root = Path(__file__).resolve().parent
# Without the checksum a file applies to every map of that name. This start would
# replace id1's own, and a map with two versions can only have one plain file.
NOT_PLAIN = {"start@015f", "dm2@b7cd"}
TOKEN = re.compile(rb'\s+|//[^\n]*|([{}])|"([^"\n]*)"')


def check(name, data):
    """Every entity must be { "key" "value" ... } with plain double quotes."""
    def fail(what):
        line = data.count(b"\n", 0, pos) + 1
        raise SystemExit(f"{name}:{line}: {what}")

    pos, inside, strings = 0, False, 0
    while pos < len(data):
        m = TOKEN.match(data, pos)
        if not m:
            fail("bad token")
        if m[1]:
            if (m[1] == b"{") == inside or strings % 2:
                fail("unbalanced entity")
            inside, strings = not inside, 0
        elif m[2] is not None:
            if not inside:
                fail("string outside an entity")
            strings += 1
        pos = m.end()
    if inside:
        fail("missing closing brace")


def pack(output, entries):
    body, directory = bytearray(), bytearray()
    for name, data in entries:
        directory += struct.pack("<56sii", name.encode(), 12 + len(body), len(data))
        body += data
    output.write_bytes(struct.pack("<4sii", b"PACK", 12 + len(body), len(directory)) + body + directory)
    print(f"{output.name}: {len(entries)} files, {output.stat().st_size} bytes")


exact, plain = [], []
for path in sorted((root / "maps").glob("*.ent")):
    name = f"maps/{path.name}"
    if not re.fullmatch(r"maps/[a-z0-9_]+@[0-9a-f]{4}\.ent", name) or len(name) > 55:
        raise SystemExit(f"{name}: expected maps/<map>@<crc>.ent, at most 55 characters")
    data = path.read_bytes().rstrip(b"\0")
    check(name, data)
    exact.append((name, data))
    mapname = path.name.split("@")[0]
    if path.stem not in NOT_PLAIN:
        plain.append((f"maps/{mapname}.ent", data))
if len(dict(plain)) != len(plain):
    raise SystemExit("two versions of a map need the same plain name; add it to NOT_PLAIN")

pack(root / "entfixes.pak", exact)
pack(root / "entfixes-plain.pak", plain)
