# Quake entity fixes

Entity fixes for 88 Quake maps, packed as `entfixes.pak`: mistyped targetnames,
monsters and items stuck in walls, broken triggers, unreachable monsters.

## Credit

The fixes come from **[quakespasm-exp](https://github.com/alexey-lysiuk/quakespasm-exp)**
by Alexey Lysiuk, where they are built into the engine. This repackages them as
ordinary external `.ent` files, taken from `Misc/entfixes/entities/new` at commit
[d57e609](https://github.com/alexey-lysiuk/quakespasm-exp/commit/d57e609e182ff279a38866bd9a071ff105bc48da).

The maps and their original entity data belong to their respective authors. The
z-fighting fix in `e1m4` is by Sander van Dijk, from QuakeSpasm.

## Install

Put `entfixes.pak` in the folder that holds the maps: `id1` for maps in `id1`, or
the mod's folder for maps in a mod. A copy in `id1` does not affect maps in a mod
folder. QSS-M loads a pak of any name. For an engine that only loads numbered
paks, rename it to the next free `pakN.pak`.

The engine must support `map@crc.ent` files. A fix loads only if the map's name
and entity checksum both match, so other versions of a map are left alone.
`external_ents 0` turns external entity files off.

A fix here takes priority over a plain `map.ent` of your own. Some fixes remove
monsters that can't be reached, which changes kill totals (`e2m4` has four fewer
scrags), so leave the pak out for speedruns.

## Changes from quakespasm-exp

- `ad_fireplace_v2`, `hellbrid`: curly quotes around edited values made plain
- `dmc3m8`: unreadable characters removed from the end of the map title
- `e1m4`: combined with QuakeSpasm's z-fighting fix

## Build

    python3 build.py

This checks the syntax of every file in `maps/` and writes `entfixes.pak`.

## License

quakespasm-exp is distributed under the GPL, version 2 or later; see `LICENSE.txt`.
