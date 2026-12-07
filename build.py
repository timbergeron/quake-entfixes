#!/usr/bin/env python3
"""Check the .ent files and pack them: python3 build.py [output.pak]"""
from pathlib import Path
import re
import struct
import sys

root = Path(__file__).resolve().parent
output = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "entfixes.pak"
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


body, directory = bytearray(), bytearray()
files = sorted((root / "maps").glob("*.ent"))
for path in files:
    name = f"maps/{path.name}"
    if not re.fullmatch(r"maps/[a-z0-9_]+@[0-9a-f]{4}\.ent", name) or len(name) > 55:
        raise SystemExit(f"{name}: expected maps/<map>@<crc>.ent, at most 55 characters")
    data = path.read_bytes().rstrip(b"\0")
    check(name, data)
    directory += struct.pack("<56sii", name.encode(), 12 + len(body), len(data))
    body += data
output.write_bytes(struct.pack("<4sii", b"PACK", 12 + len(body), len(directory)) + body + directory)
print(f"{output}: {len(files)} files, {output.stat().st_size} bytes")
