#!/usr/bin/env python3
"""Find z-fighting between brush entities and the world in Quake maps.

Works on the .bsp geometry, without running the game. Every brush entity is put
in each position where it comes to rest (door closed and open, secret door end,
plat up and down, train stops) and its faces are compared with the world and
with other brush entities. Two faces flicker when they are on the same plane,
face the same way, overlap, and have open space in front of them.

    find_zfight.py ~/quake/id1                      scan a game folder
    find_zfight.py ~/quake/id1 --map e1m1 --map dm4 only these maps
    find_zfight.py ~/quake/id1 --csv out.csv        write every finding
    find_zfight.py ~/quake/id1 --no-ents            ignore external .ent files

PATH is a game folder, a .bsp or a .pak. Positions follow the id1 QuakeC, so
doors from mods that move differently can be wrong. World faces that overlap
each other, rotating entities and flicker seen only while something is moving
are not checked.
"""
import argparse
import binascii
import csv
import glob
import math
import os
import re
import struct
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

PLANE_EPS = 0.02    # units; the depth buffer separates anything further apart
MIN_AREA = 16.0     # square units
LIGHT_EPS = 6       # lightmap steps; smaller differences are hard to see
MIN_WIDTH = 0.5     # ignore slivers thinner than this
HIDDEN_TEX = ("clip", "trigger", "skip", "hint", "hintskip", "origin", "null", "nodraw")
CONTENTS_SOLID = -2

# ---------------------------------------------------------------- vectors


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def yaw_vectors(pitch, yaw):
    sp, cp = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
    sy, cy = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    # roll is always 0 for these entities
    return (cp * cy, cp * sy, -sp), (sy, -cy, 0.0), (sp * cy, sp * sy, cp)


# ---------------------------------------------------------------- bsp

class BadMap(Exception):
    pass


class Bsp:
    def __init__(self, data):
        self.data = data
        if len(data) < 124:
            raise BadMap("too short")
        ident = data[:4]
        if struct.unpack("<i", ident)[0] == 29:
            face, edge, mark, node = "<HhihH4Bi", "<HH", "H", "<i2h6hHH"
            leafs = "<ii6hHH4B"
        elif ident == b"BSP2":
            face, edge, mark, node = "<iiiii4Bi", "<II", "I", "<i2i6fII"
            leafs = "<ii6fII4B"
        elif ident == b"2PSB":
            face, edge, mark, node = "<iiiii4Bi", "<II", "I", "<i2i6hII"
            leafs = "<ii6hII4B"
        else:
            raise BadMap("not a Quake bsp")
        lumps = [struct.unpack_from("<ii", data, 4 + i * 8) for i in range(15)]

        def read(i, fmt):
            ofs, size = lumps[i]
            step = struct.calcsize(fmt)
            return list(struct.iter_unpack(fmt, data[ofs:ofs + size // step * step]))

        ofs, size = lumps[0]
        self.entcrc = binascii.crc_hqx(data[ofs:ofs + max(size - 1, 0)], 0xFFFF)
        self.enttext = data[ofs:ofs + size].split(b"\0")[0].decode("latin-1")
        self.planes = read(1, "<4fi")
        self.verts = read(3, "<3f")
        self.nodes = read(5, node)
        self.short_nodes = node == "<i2h6hHH"
        self.texinfo = read(6, "<8fii")
        self.faces = read(7, face)
        self.leafs = read(10, leafs)
        self.edges = read(12, edge)
        self.surfedges = [e[0] for e in read(13, "<i")]
        self.models = read(14, "<9f7i")
        self.textures = self.read_textures(*lumps[2])
        ofs, size = lumps[8]
        self.light = data[ofs:ofs + size]

    def read_textures(self, ofs, size):
        if size < 4:
            return []
        out = []
        for i in range(struct.unpack_from("<i", self.data, ofs)[0]):
            t = struct.unpack_from("<i", self.data, ofs + 4 + i * 4)[0]
            if t < 0:
                out.append(("", 64, 64))
                continue
            name, w, h = struct.unpack_from("<16sII", self.data, ofs + t)
            out.append((name.split(b"\0")[0].decode("latin-1").lower(), w or 64, h or 64))
        return out

    def face(self, i):
        f = self.faces[i]
        nx, ny, nz, dist, _ = self.planes[f[0]]
        if f[1]:
            nx, ny, nz, dist = -nx, -ny, -nz, -dist
        pts = []
        for k in range(f[2], f[2] + f[3]):
            e = self.surfedges[k]
            pts.append(self.verts[self.edges[e][0] if e >= 0 else self.edges[-e][1]])
        info = self.texinfo[f[4]]
        tex = self.textures[info[8]] if 0 <= info[8] < len(self.textures) else ("", 64, 64)
        return Face((nx, ny, nz), dist, pts, info, tex, f[5], f[9])

    def contents(self, p):
        n = self.models[0][9]
        while n >= 0:
            node = self.nodes[n]
            pl = self.planes[node[0]]
            n = node[1] if pl[0] * p[0] + pl[1] * p[1] + pl[2] * p[2] >= pl[3] else node[2]
            if n < 0 and n + 65536 < len(self.nodes) and self.short_nodes:
                n += 65536  # more than 32767 nodes in the old format
        return self.leafs[-1 - n][0]


class Face:
    __slots__ = ("normal", "dist", "pts", "info", "tex", "style", "lightofs")

    def __init__(self, normal, dist, pts, info, tex, style, lightofs):
        self.normal, self.dist, self.pts, self.info, self.tex = normal, dist, pts, info, tex
        self.style, self.lightofs = style, lightofs

    def texcoord(self, p):
        i = self.info
        return (dot(p, i[0:3]) + i[3], dot(p, i[4:7]) + i[7])


    def light(self, bsp, p):
        """Baked light level at p, 0 to 255."""
        if not bsp.light or self.info[9] & 1:
            return 255
        if self.lightofs < 0 or self.style == 255:
            return 0
        st = [self.texcoord(q) for q in self.pts]
        lo = [math.floor(min(c[i] for c in st) / 16) for i in (0, 1)]
        hi = [math.ceil(max(c[i] for c in st) / 16) for i in (0, 1)]
        w = hi[0] - lo[0] + 1
        c = self.texcoord(p)
        x, y = [min(max(round(c[i] / 16) - lo[i], 0), hi[i] - lo[i]) for i in (0, 1)]
        ofs = self.lightofs + y * w + x
        return bsp.light[ofs] if ofs < len(bsp.light) else 0


def plane_key(n):
    return tuple(int(round(c * 200)) for c in n)


# ---------------------------------------------------------------- entities

TOKEN = re.compile(r'\s+|//[^\n]*|([{}])|"([^"]*)"|([^\s{}"]+)')


def parse_ents(text):
    ents, cur, key = [], None, None
    for m in TOKEN.finditer(text):
        if m.group(1) == "{":
            cur, key = {}, None
        elif m.group(1) == "}":
            if cur is not None:
                ents.append(cur)
            cur = None
        elif cur is not None and (m.group(2) is not None or m.group(3) is not None):
            tok = m.group(2) if m.group(2) is not None else m.group(3)
            if key is None:
                key = tok.strip()
            else:
                cur[key] = tok
                key = None
    return ents


def num(ent, key, default=0.0):
    try:
        return float(ent.get(key, "").split()[0])
    except (IndexError, ValueError):
        return default


def vec(ent, key):
    try:
        v = [float(x) for x in ent.get(key, "").split()[:3]]
    except ValueError:
        v = []
    return tuple(v) if len(v) == 3 else (0.0, 0.0, 0.0)


def angles_of(ent):
    return (0.0, num(ent, "angle"), 0.0) if "angle" in ent else vec(ent, "angles")


def movedir(ent):
    a = angles_of(ent)
    if a == (0.0, -1.0, 0.0):
        return (0.0, 0.0, 1.0)
    if a == (0.0, -2.0, 0.0):
        return (0.0, 0.0, -1.0)
    return yaw_vectors(a[0], a[1])[0]


def poses(ent, model, corners):
    """Resting origins of a brush entity as [(label, origin)]."""
    cls = ent.get("classname", "")
    org = vec(ent, "origin")
    # the engine grows submodel bounds by one unit on each side
    mins = tuple(c - 1 for c in model[0:3])
    maxs = tuple(c + 1 for c in model[3:6])
    size = tuple(b - a for a, b in zip(mins, maxs))
    flags = int(num(ent, "spawnflags"))

    if cls in ("func_door", "func_button"):
        d = movedir(ent)
        lip = num(ent, "lip") or (8.0 if cls == "func_door" else 4.0)
        end = add(org, mul(d, abs(dot(d, size)) - lip))
        if cls == "func_button":
            return [("out", org), ("pressed", end)]
        if flags & 1:
            return [("at start", end), ("moved", org)]
        return [("closed", org), ("open", end)]
    if cls == "func_door_secret":
        a = angles_of(ent)
        fwd, right, up = yaw_vectors(a[0], a[1])
        width = num(ent, "t_width") or abs(dot(up if flags & 4 else right, size))
        length = num(ent, "t_length") or abs(dot(fwd, size))
        if flags & 4:
            mid = add(org, mul(up, -width))
        else:
            mid = add(org, mul(right, width * (1 - (flags & 2))))
        return [("closed", org), ("halfway", mid), ("open", add(mid, mul(fwd, length)))]
    if cls == "func_plat":
        height = num(ent, "height") or size[2] - 8
        return [("up", org), ("down", add(org, (0, 0, -height)))]
    if cls in ("func_train", "func_train2"):
        out, seen, name = [], set(), ent.get("target")
        while name and name not in seen and name in corners:
            seen.add(name)
            c = corners[name]
            o = vec(c, "origin")
            out.append(("stop " + name, tuple(a - b for a, b in zip(o, mins))))
            name = c.get("target")
        return out
    return [("fixed", org)]


def modes(ent):
    f = int(num(ent, "spawnflags"))
    return frozenset(m for m, bit in (("easy", 256), ("normal", 512), ("hard", 1024), ("dm", 2048))
                     if not f & bit)


# ---------------------------------------------------------------- overlap

def clip_overlap(a, b, normal):
    """Overlap of two convex polygons lying on one plane, projected to 2D."""
    ax = max(range(3), key=lambda i: abs(normal[i]))
    u, v = [i for i in range(3) if i != ax]
    poly = [(p[u], p[v]) for p in a]
    clip = [(p[u], p[v]) for p in b]
    if (max(p[0] for p in poly) <= min(p[0] for p in clip) or
            max(p[0] for p in clip) <= min(p[0] for p in poly) or
            max(p[1] for p in poly) <= min(p[1] for p in clip) or
            max(p[1] for p in clip) <= min(p[1] for p in poly)):
        return None
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(clip, clip[1:] + clip[:1])) < 0:
        clip.reverse()
    for c, d in zip(clip, clip[1:] + clip[:1]):
        ex, ey = d[0] - c[0], d[1] - c[1]
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            sp = ex * (p[1] - c[1]) - ey * (p[0] - c[0])
            sq = ex * (q[1] - c[1]) - ey * (q[0] - c[0])
            if sp >= 0:
                out.append(p)
            if (sp > 0 > sq) or (sp < 0 < sq):
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = out
        if len(poly) < 3:
            return None
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2
    if area <= 0:
        return None
    w = max(p[0] for p in poly) - min(p[0] for p in poly)
    h = max(p[1] for p in poly) - min(p[1] for p in poly)
    if min(w, h) < MIN_WIDTH:
        return None
    cu = sum(p[0] for p in poly) / len(poly)
    cv = sum(p[1] for p in poly) / len(poly)
    center = [0.0] * 3
    center[u], center[v] = cu, cv
    center[ax] = (dot(a[0], normal) - normal[u] * cu - normal[v] * cv) / normal[ax]
    return area / abs(normal[ax]), tuple(center)


def same_look(bsp, fa, oa, fb, ob, p):
    """True if both faces show the same texels and light at p, so flicker is hard to see."""
    if fa.tex[0] != fb.tex[0]:
        return False
    for q in (p, add(p, (7, 5, 3))):
        sa = fa.texcoord(add(q, mul(oa, -1)))
        sb = fb.texcoord(add(q, mul(ob, -1)))
        for a, b, size in zip(sa, sb, fa.tex[1:3]):
            d = (a - b) % size
            if min(d, size - d) > 0.5:
                return False
    return abs(fa.light(bsp, add(p, mul(oa, -1))) - fb.light(bsp, add(p, mul(ob, -1)))) <= LIGHT_EPS


def viewpoint(bsp, p, n):
    """A player origin in open space with a clear line to p, for setpos."""
    side = (n[1], -n[0], 0.0) if abs(n[2]) < 0.7 else (1.0, 0.0, 0.0)
    for dist in (128, 96, 64, 48, 32, 20):
        for s in (0.5, -0.5, 0.0, 1.0, -1.0):
            eye = add(add(p, mul(n, dist)), mul(side, dist * s))
            path = [add(p, mul(add(eye, mul(p, -1)), t / 12)) for t in range(1, 13)]
            path[0] = add(path[0], n)
            if any(bsp.contents(q) == CONTENTS_SOLID for q in path):
                continue
            d = add(p, mul(eye, -1))
            yaw = math.degrees(math.atan2(d[1], d[0]))
            pitch = -math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
            return "setpos %d %d %d %d %d 0" % (eye[0], eye[1], eye[2] - 22, pitch, yaw)
    return ""


class Placed:
    """One brush entity in one resting position."""

    def __init__(self, idx, ent, faces, label, pose_no, origin):
        self.idx, self.ent, self.label, self.pose_no, self.origin = idx, ent, label, pose_no, origin
        self.faces = []
        for f in faces:
            self.faces.append((f, f.dist + dot(f.normal, origin), [add(p, origin) for p in f.pts]))
        self.by_plane = defaultdict(list)
        for item in self.faces:
            self.by_plane[plane_key(item[0].normal), math.floor(item[1])].append(item)
        pts = [p for _, _, ps in self.faces for p in ps]
        self.lo = [min(p[i] for p in pts) for i in range(3)]
        self.hi = [max(p[i] for p in pts) for i in range(3)]

    def touches(self, o):
        return all(self.lo[i] <= o.hi[i] + 1 and o.lo[i] <= self.hi[i] + 1 for i in range(3))


def can_coexist(a, b):
    """Skip pairs of positions that are never seen together."""
    if a.idx == b.idx or not (modes(a.ent) & modes(b.ent)):
        return False
    if a.pose_no and b.pose_no:
        if a.ent.get("classname") != b.ent.get("classname"):
            return False
        name = a.ent.get("targetname")
        return a.pose_no == b.pose_no and bool(name) and name == b.ent.get("targetname")
    # partners opened by the same trigger leave together
    if a.pose_no != b.pose_no:
        name = a.ent.get("targetname")
        if name and name == b.ent.get("targetname"):
            return False
    return True


def scan(bsp, enttext):
    ents = parse_ents(enttext)
    corners = {}
    for e in ents:
        if e.get("classname", "").startswith("path_") and e.get("targetname"):
            corners.setdefault(e["targetname"], e)

    def visible_faces(m):
        out = []
        for i in range(m[14], m[14] + m[15]):
            f = bsp.face(i)
            if len(f.pts) >= 3 and f.tex[0] not in HIDDEN_TEX:
                out.append(f)
        return out

    placed = []
    for idx, e in enumerate(ents):
        cls, name = e.get("classname", ""), e.get("model", "")
        if not re.fullmatch(r"\*\d+", name) or cls.startswith("trigger_") or "rotat" in cls:
            continue
        if cls == "func_movewall" or "rotate" in e.get("target", ""):
            continue
        mi = int(name[1:])
        if not 0 < mi < len(bsp.models):
            continue
        faces = visible_faces(bsp.models[mi])
        if not faces:
            continue
        for k, (label, org) in enumerate(poses(e, bsp.models[mi], corners)):
            placed.append(Placed(idx, e, faces, label, k, org))
    if not placed:
        return []

    world = defaultdict(list)
    for f in visible_faces(bsp.models[0]):
        world[plane_key(f.normal), math.floor(f.dist)].append(f)

    hits = defaultdict(lambda: [0.0, 0.0, None])

    def record(a, other, fa, fb, ob, res):
        area, center = res
        if fa.tex[0].startswith("sky") and fb.tex[0].startswith("sky"):
            return
        front = add(center, mul(fa.normal, 0.5))
        if bsp.contents(front) == CONTENTS_SOLID:
            return
        same = same_look(bsp, fa, a.origin, fb, ob, center)
        h = hits[a, other, same]
        h[0] += area
        if area > h[1]:
            h[1], h[2] = area, (center, fa.normal, fa.tex[0], fb.tex[0])

    for a in placed:
        for f, dist, pts in a.faces:
            key = plane_key(f.normal)
            for bucket in {math.floor(dist - PLANE_EPS), math.floor(dist + PLANE_EPS)}:
                for w in world.get((key, bucket), ()):
                    if abs(w.dist - dist) < PLANE_EPS and dot(w.normal, f.normal) > 0.99999:
                        res = clip_overlap(pts, w.pts, f.normal)
                        if res:
                            record(a, None, f, w, (0, 0, 0), res)
    placed.sort(key=lambda p: p.lo[0])
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            if b.lo[0] > a.hi[0] + 1:
                break
            if not a.touches(b) or not can_coexist(a, b):
                continue
            for f, dist, pts in a.faces:
                key = plane_key(f.normal)
                for bucket in {math.floor(dist - PLANE_EPS), math.floor(dist + PLANE_EPS)}:
                    for g, gdist, gpts in b.by_plane.get((key, bucket), ()):
                        if abs(gdist - dist) < PLANE_EPS and dot(g.normal, f.normal) > 0.99999:
                            res = clip_overlap(pts, gpts, f.normal)
                            if res:
                                record(a, b, f, g, b.origin, res)

    rows = []
    for (a, b, same), (area, _, best) in hits.items():
        if area < MIN_AREA:
            continue
        center, normal, ta, tb = best
        m = modes(a.ent) & modes(b.ent) if b else modes(a.ent)
        rows.append({
            "severity": "low" if same else "high",
            "area": round(area),
            "class": a.ent.get("classname", ""),
            "model": a.ent["model"],
            "position": a.label,
            "against": "%s %s (%s)" % (b.ent.get("classname"), b.ent["model"], b.label) if b else "world",
            "textures": ta + " / " + tb,
            "at": "%d %d %d" % center,
            "modes": " ".join(x for x in ("easy", "normal", "hard", "dm") if x in m),
            "view": viewpoint(bsp, center, normal),
        })
    rows.sort(key=lambda r: (r["severity"] != "high", -r["area"]))
    return rows


# ---------------------------------------------------------------- files

def pak_files(path):
    with open(path, "rb") as f:
        head = f.read(12)
        if len(head) < 12 or head[:4] != b"PACK":
            return
        _, ofs, size = struct.unpack("<4sii", head)
        f.seek(ofs)
        table = f.read(size)
        for name, pos, length in struct.iter_unpack("<56sii", table[:len(table) // 64 * 64]):
            yield name.split(b"\0")[0].decode("latin-1").lower(), pos, length


def collect(path):
    """Returns maps as (name, file, offset, size) and .ent files by name."""
    maps, ents = [], {}

    def take(name, src, pos, size):
        base = os.path.basename(name)
        if name.endswith(".bsp") and not base.startswith("b_"):
            maps.append((base[:-4], src, pos, size))
        elif name.endswith(".ent"):
            ents.setdefault(base[:-4], (src, pos, size))

    if os.path.isfile(path) and path.lower().endswith(".bsp"):
        files, paks = [path], []
    elif os.path.isfile(path):
        files, paks = [], [path]
    else:
        files = sorted(glob.glob(os.path.join(glob.escape(path), "maps", "*")))
        paks = sorted(glob.glob(os.path.join(glob.escape(path), "*.pak")) +
                      glob.glob(os.path.join(glob.escape(path), "paks", "*.pak")))
        # the engine's own pak holds .ent fixes for some id maps
        paks += glob.glob(os.path.join(glob.escape(os.path.dirname(os.path.abspath(path))), "*.pak"))
    for f in files:
        take(os.path.basename(f).lower(), f, 0, os.path.getsize(f))
    for p in paks:
        for name, pos, size in pak_files(p):
            if name.startswith("maps/") and name.count("/") == 1:
                take(name, p, pos, size)
    return maps, ents


def load(src):
    path, pos, size = src
    with open(path, "rb") as f:
        f.seek(pos)
        return f.read(size)


def scan_job(job):
    name, src, ents = job
    try:
        bsp = Bsp(load(src))
        text, used = bsp.enttext, ""
        for n in ("%s@%04x" % (name, bsp.entcrc), name):
            if n in ents:
                text, used = load(ents[n]).decode("latin-1"), n + ".ent"
                break
        rows = scan(bsp, text)
    except (BadMap, struct.error, IndexError, ValueError, ZeroDivisionError) as e:
        return name, src[0], "", [], "%s: %s" % (type(e).__name__, e)
    return name, src[0], used, rows, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="+", help="game folder, .bsp or .pak")
    ap.add_argument("--map", action="append", help="only this map; can be repeated")
    ap.add_argument("--no-ents", action="store_true", help="ignore external .ent files")
    ap.add_argument("--low", action="store_true", help="also print overlaps where both faces look the same")
    ap.add_argument("--csv", help="write every finding to this file")
    args = ap.parse_args()

    jobs = []
    for path in args.path:
        if not os.path.exists(path):
            ap.error("no such path: " + path)
        maps, ents = collect(path)
        for name, src, pos, size in maps:
            if args.map and name not in [m.lower() for m in args.map]:
                continue
            mine = {} if args.no_ents else {k: v for k, v in ents.items() if k.split("@")[0] == name}
            jobs.append((name, (src, pos, size), mine))

    table, failed, affected = [], [], 0
    with ProcessPoolExecutor() as pool:
        for name, src, used, rows, err in pool.map(scan_job, jobs, chunksize=4):
            if err:
                failed.append("%s (%s): %s" % (name, src, err))
            for r in rows:
                table.append(dict(map=name, source=src, ent=used, **r))
            show = [r for r in rows if args.low or r["severity"] == "high"]
            affected += any(r["severity"] == "high" for r in rows)
            if show:
                print("%s  [%s%s]" % (name, os.path.basename(src), ", " + used if used else ""))
            for r in show:
                print("  %-4s %6d  %s %s %s vs %s  %s  [%s]  %s" % (
                    r["severity"], r["area"], r["class"], r["model"], r["position"],
                    r["against"], r["textures"], r["modes"], r["view"] or "at " + r["at"]))
    if args.csv:
        cols = ["map", "severity", "area", "class", "model", "position", "against", "textures",
                "at", "modes", "view", "ent", "source"]
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, cols)
            w.writeheader()
            w.writerows(table)
    for f in failed:
        print("could not read " + f, file=sys.stderr)
    print("%d maps scanned, %d with likely visible z-fighting" % (len(jobs) - len(failed), affected))


if __name__ == "__main__":
    main()
