# Quake entity fixes

Entity fixes for 106 Quake maps, packed as a `.pak`: mistyped targetnames,
monsters and items stuck in walls, broken triggers, unreachable monsters, and
z-fighting (surfaces that flicker where a door or lift overlaps a wall).

## Credit

88 of the fixes come from **[quakespasm-exp](https://github.com/alexey-lysiuk/quakespasm-exp)**
by Alexey Lysiuk, where they are built into the engine. This repackages them as
ordinary external `.ent` files, taken from `Misc/entfixes/entities/new` at commit
[d57e609](https://github.com/alexey-lysiuk/quakespasm-exp/commit/d57e609e182ff279a38866bd9a071ff105bc48da).

The z-fighting fixes in `e1m1`, `e1m2`, `e1m4`, `e2m2`, `e2m3` and `e2m7` are by
Sander van Dijk, from the `quakespasm.pak` that ships with
[QuakeSpasm](https://sourceforge.net/projects/quakespasm/).

The z-fighting fixes in `arma4`, `ctf2m8`, `dm2`, `dm2_nq`, `e1m3`, `e2m1`, `e4m3`,
`e4m8`, `experimental_rc`, `kashmirdm2`, `pocket_bf`, `rayexpo3` and `xarena3` are
new here. Each changed line is marked with a comment. `dm2` has two files, for the
id version and for a relit one.

The maps and their original entity data belong to their respective authors.

## Which pak

Use one, not both.

| | `entfixes.pak` (recommended) | `entfixes-plain.pak` |
|---|---|---|
| File names | `map@crc.ent` | `map.ent` |
| Applies to | only the exact version of the map it was made for | any map with that name |
| Your own loose `map.ent` | ignored | wins in QSS-M |
| Maps | 106 | 105 |

`entfixes-plain.pak` is for people who keep their own `.ent` files. It has no
checksum to go by, so a different map or version with the same name gets the wrong
entities and may not work. It leaves out `start`, which would replace the one in
`id1`.

If your engine ships `quakespasm.pak`, as QSS-M does, its `map@crc.ent` files for
the six van Dijk maps listed under Credit win over any plain `map.ent`, yours too.
For `e1m4` that means only `entfixes.pak` adds the quakespasm-exp fix.

Your own file wins when it is loose in the `maps` folder next to the pak. Engines
that search paks before loose files will use the pak's copy instead.

## Install

Put the pak in the folder that holds the maps: `id1` for maps in `id1`, or
the mod's folder for maps in a mod. A copy in `id1` does not affect maps in a mod
folder. QSS-M loads a pak of any name. For an engine that only loads numbered
paks, rename it to the next free `pakN.pak`.

The engine must support external `.ent` files, including `map@crc.ent` names for
`entfixes.pak`. `external_ents 0` turns external entity files off.

Some fixes remove monsters that can't be reached, which changes kill totals
(`e2m4` has four fewer scrags), so leave the pak out for speedruns.

## Changes from quakespasm-exp

- `ad_fireplace_v2`, `hellbrid`: curly quotes around edited values made plain
- `dmc3m8`: unreadable characters removed from the end of the map title
- `e1m4`: combined with QuakeSpasm's z-fighting fix

## Build

    python3 build.py

This checks the syntax of every file in `maps/` and writes both paks.

## License

quakespasm-exp is distributed under the GPL, version 2 or later; see `LICENSE.txt`.
