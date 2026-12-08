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

## Changes by map

Every edit, compared with the entities inside the original map. `*12` is the number
of a brush model, and three numbers are a position. The reasons given for the
quakespasm-exp fixes are from its commit messages.

- **`ad_e1m3`**: gargoyle statues no longer count as monsters, which makes 100% kills possible
  - `monster_gargoyle` at `1400 672 492` and `1472 1928 300`: `nomonstercount` set to `1`
- **`ad_fireplace_v2`**: staircase "doors" no longer link, which stops an error printed on every load
  - `func_door` `*16`, `*17`, `*18`, `*19` and `*20`: `spawnflags` changed from `0` to `4`
- **`ad_shamsp4`**: removes an unused corpse-to-zombie setup, which makes 100% kills possible
  - removed `trigger_once` `*170`
  - removed `misc_player` at `1384 -416 280`
  - removed `monster_zombie` at `1396 -416 280`
  - removed 2 `trigger_relay` at `1356 -408 260` and `1356 -424 260`
  - removed `info_teleport_destination` at `1392 -416 280`
- **`add`**: secret elevator is drawn in the right place
  - `func_train` `*34`: `angle` `-1` removed
- **`add2`**: removes two shamblers that never teleport in, which makes 100% kills possible
  - removed 2 `func_spawn` at `1120 1280 -320` and `1352 1280 -320`
- **`alk12b`**: two monsters now spawn, which makes 100% kills possible
  - `func_spawn` at `1520 976 -128`: `targetname` changed from `mm01b` to `mm01a`
  - `func_spawn` at `1680 1488 -720`: `targetname` changed from `mm01c` to `mm01a`
- **`apsp1`**: elevator is drawn in the right place
  - `func_train` `*10`: `angle` `-1` removed
- **`arma4`**: fixes z-fighting between the raised grate and the floor
  - `func_door` `*1`: `lip` changed from `64` to `65`
- **`base_debris`**: removes monsters that never teleport in on the lower skills, which makes 100% kills possible
  - `monster_pyro` at `1728 952 128`: `spawnflags` set to `768`
  - `monster_enforcer` at `1856 952 88` and `1856 1024 88`: `spawnflags` set to `256`
- **`bbelief6`**: you can escape the spike trap
  - `info_teleport_destination` `traptele`: moved from `1663 -1423 -186` to `1643 -1423 -186`
- **`blitz1000`**: the missing thunderbolt now spawns
  - `weapon_lightning`: moved from `-288 792 440` to `-288 808 440`
- **`casana`**: makes 100% kills possible and fixes object errors
  - removed 5 `trigger_teleport` at `-1096 2856 392`, `-2808 -2656 152`, `-1336 1536 152`, `-2792 680 280` and `-344 1144 216`
  - `trigger_teleport` `ster_a_2`: moved from `-1104 3088 392` to `-1120 3088 392`
- **`castlez`**: makes 100% kills possible
  - `trigger_secret` `*138`: `target` set to `bitch2`
- **`catatonic`**: removes a quad secret you can't reach, limits one teleporter to deathmatch to stop an object error, and fixes missing door sounds
  - `func_door_secret` `*99` and `*105`: `sounds` changed from `4` to `3`
  - removed `trigger_counter` at `-399 1184 -688`
  - removed `item_artifact_super_damage` at `-496 1280 -672`
  - removed `trigger_secret` `*112`
  - `trigger_teleport` `*170`: `spawnflags` set to `1792`
- **`coe1`**: elevator is drawn in the right place
  - `func_train` `*16`: `angle` `-1` removed
- **`coger`**: removes a broken teleporter
  - removed `trigger_teleport` `*66`
- **`contract`**: you no longer get stuck in a lamp after falling into the sky
  - `info_teleport_destination` `sky4`: moved from `3888 -712 280` to `3888 -712 260`
- **`ctf2m8`**: fixes z-fighting between the lowered lifts and the walls
  - `func_plat` `*10` and `*16`: `origin` set to `-0.125 -0.125 0`
  - `func_plat` `*15` and `*30`: `origin` set to `-0.125 0 0`
- **`ctsj_ionous`**: the fifth secret can be reached on every skill
  - `trigger_counter` at `1096 -2280 992`: `spawnflags` changed from `769` to `1`
- **`darkfst`**: two teleported fiends no longer get stuck at the top
  - `info_teleport_destination`: moved from `-2315 761 -143` to `-2315 761 -163` and from `-2312 944 -144` to `-2312 944 -164`
- **`discord2`**: the player no longer starts stuck, and two shell boxes no longer float
  - `info_player_start`: moved from `528 -64 32` to `528 -64 24`
  - `item_shells`: moved from `-544 -1696 -256` to `-544 -1716 -256` and from `-416 -1696 -256` to `-416 -1716 -256`
- **`dm2`**: fixes z-fighting between the raised bars and the wall above them (same edits in both versions)
  - `func_door` `*12` and `*13`: `origin` set to `-0.125 0 0`
- **`dm2_nq`**: fixes z-fighting between the raised bars and the wall above them
  - `func_door` `*12` and `*13`: `origin` set to `-0.125 0 0`
- **`dmc3m8`**: avoids getting blocked, and cleans up the map title
  - `worldspawn`: unreadable characters removed from `message`
  - `monster_wizard` at `-2840 360 40`: `targetname` changed from `wceairmon` to `wair2mon`
- **`dv4`**: an enforcer teleports to the right place, and a misspelled defender now spawns
  - `trigger_teleport` `*30`: `target` changed from `bum3` to `bumc`
  - `info_teleport_destination` `bumc`: moved from `-1280 -64 -160` to `-1280 -64 -190`
  - `monster_defendef` at `128 448 -128`: `classname` changed from `monster_defendef` to `monster_defender`
- **`dv5`**: moves two vorelings inside the level and telefrags two leftover soldiers at the exit, which makes 100% kills possible
  - `monster_voreling`: moved from `1006 1050 -54` to `1006 1050 -254` and from `918 1122 -46` to `918 1122 -246`
  - removed `trigger_once` `*93`
  - `trigger_teleport` `*107` and `*111`: `targetname` changed from `gutl` to `gutk`
- **`dwroae_m3a`**: removes a hell knight that never teleports in, which makes 100% kills possible, and a teleport destination without a name
  - removed `info_teleport_destination` at `1376 1584 456`
  - removed `monster_hell_knight` at `-1472 432 640`
- **`e1m1`**: fixes z-fighting
  - `func_door` `*15`: `lip` set to `7`
- **`e1m2`**: fixes z-fighting
  - `func_door` `*33`: `angle` changed from `90` to `91`
  - `func_door` `*34`: `angle` changed from `270` to `269`
- **`e1m3`**: fixes z-fighting between an open lid and the floor, and between a train and the wall at its last stop
  - `path_corner`: moved from `1496 296 -88` to `1496.125 296 -88` and from `1496 292 -80` to `1496.125 292 -80`
  - `func_door` `*28`: `origin` set to `0 0 -0.125`
- **`e1m4`**: an ogre always teleports to the silver key door, which makes 100% kills possible on normal and above; also fixes z-fighting
  - `func_door` `*33`: `spawnflags` `1` removed
  - `func_door_secret` `*53` and `*60`: `t_length` set to `73`
- **`e2m1`**: fixes z-fighting on a raised door and three open secret doors
  - `func_door_secret` `*25`: `t_width` set to `121`
  - `func_door_secret` `*37` and `*38`: `t_length` set to `113`
  - `func_door` `*62`: `origin` set to `0 -0.125 0`
- **`e2m2`**: fixes z-fighting
  - `func_door` `*13`: `lip` set to `7`
  - `path_corner`: both moved from `-16 280 104` to `-15 280 104`
- **`e2m3`**: fixes z-fighting
  - `func_door` `*25`: `lip` set to `7`
  - `func_door_secret` `*26`, `*37`, `*38` and `*66`: `t_length` set to `65`
- **`e2m4`**: removes four scrags that never appear, which makes 100% kills possible on normal and above
  - removed 4 `trigger_teleport` `*41`, `*42`, `*43` and `*44`
  - removed 4 `monster_wizard` at `216 2720 280`, `216 2656 280`, `216 2592 280` and `216 2528 280`
  - removed 2 `trigger_relay` at `-128 1664 280` and `216 2760 200`
- **`e2m7`**: fixes z-fighting
  - `func_door` `*40`: `origin` set to `-1 0 0`
- **`e4m3`**: fixes z-fighting between the opened grave lids and the ground
  - `func_door` `*35`, `*38`, `*41` and `*44`: `origin` set to `0 0 -0.125`
- **`e4m8`**: fixes z-fighting between a raised door and the wall
  - `func_door` `*16`: `origin` set to `0 -0.125 0`, `lip` set to `7`
- **`ejm2`**: all monsters now teleport in, which makes 100% kills possible
  - `trigger_once` `*77`: `target` changed from `mostadoo3` to `monstadoo3`
- **`eoem7`**: you no longer get blocked on easy
  - `trigger_counter` at `776 1240 -104`: `spawnflags` set to `256`
  - added `trigger_counter` at `776 1240 -136` with `count` `1`, `spawnflags` `1536`, `target` `cellar` and `targetname` `bob`
- **`experimental_rc`**: fixes z-fighting between the raised secret door and the wall
  - `func_door` `*10`: `origin` set to `0 -0.125 0`
- **`fc1m1`**: two missing monsters now spawn, which makes 100% kills possible
  - `monster_army` at `2112 288 96` and `2112 480 96`: `spawnflags` `64` removed
- **`fc1m3`**: two hell knights now spawn when you take the gold key, which makes 100% kills possible
  - `monster_hell_knight` at `640 -304 32` and `640 432 32`: `targetname` changed from `gkey` to `wave1`
- **`fc1m4`**: three missing monsters now spawn, which makes 100% kills possible
  - `monster_hell_knight` at `576 960 -224`: `targetname` set to `gk1`
  - `monster_demon1` at `-96 64 -160`: `targetname` changed from `k1_open` to `k1_out`
  - `monster_shalrath` at `288 -1792 32`: `targetname` set to `k_ambush_2`
- **`flesh2`**: a missing monster now spawns, which makes 100% kills possible
  - `monster_demon1` at `680 0 -208`: `targetname` `m6` removed, `target` set to `m6`
- **`fortress_1_1`**: the red armor secret counts without an exact jump
  - `trigger_secret` `*165`: `origin` set to `0 0 -48`
- **`godsjt`**: a hell knight and a shambler no longer get stuck in midair after teleporting; removes a secret you can't reach
  - removed `trigger_secret`
  - `info_teleport_destination`: moved from `-1366 176 -340` to `-1366 176 -360` and from `-750 66 290` to `-750 66 260`
- **`gsh_tod`**: fixes an object error
  - removed `path_corner` at `3148 -1048 -1853`
  - `path_corner` at `1656 404 -1496`: `target` set to `cw5wp2`
- **`haunting`**: two missing monsters now spawn, which makes 100% kills possible
  - `monster_ogre` at `-336 -848 -224` and `-64 -1008 -216`: `target` set to `m2c`
- **`hellbrid`**: a stronger push, so you don't get stuck in the wind tunnel
  - `trigger_push` `*23`: `speed` changed from `50` to `90`
- **`hrim_sp1`**: elevator is drawn in the right place
  - `func_train` `*50`: `angle` `-1` removed
- **`insides`**: removes a level exit with no map set, which fixes an object error
  - removed `trigger_changelevel` `*243`
- **`jam6_necros`**: removes a stray object
  - removed `_misc_model` at `464 2816 40`
- **`jjj2_dfl`**: removes two lightning entities without a target, which fixes object errors
  - removed 2 `misc_lightning_start` at `2596 2408 1944` and `-896 1128 1696`
- **`kashmirdm2`**: fixes z-fighting between the raised bars and the wall above them
  - `func_door` `*12` and `*13`: `origin` set to `-0.125 0 0`
- **`megad2lvl3`**: the 25th secret counts without looking up
  - `trigger_secret` `*238`: `angle` `-2` removed
- **`n3sp02`**: music works, and a large monster no longer spawns stuck near the exit
  - `trigger_command` at `-1744 640 832`: `message` changed from `mp3 play n3sp02-a\n` to `music n3sp02-a\n`
  - `trigger_command` at `-1536 640 816`: `message` changed from `mp3 play n3sp02-b\n` to `music n3sp02-b\n`
  - `func_spawn_small` `door4`: moved from `512 -224 1112` to `512 -240 1112`
- **`n3sp02_2`**: music works
  - `trigger_command` at `-320 -448 496`: `message` changed from `mp3 play n3sp02-f\n` to `music n3sp02-f\n`
  - `trigger_command` at `-320 -448 496`: `message` changed from `mp3 play n3sp02-c\n` to `music n3sp02-c\n`
  - `trigger_command` at `-320 -448 496`: `message` changed from `mp3 play n3sp02-e\n` to `music n3sp02-e\n`
  - `trigger_command` at `-592 -1264 -576`: `message` changed from `mp3 stop` to `music_stop`
  - `trigger_command` at `-928 -1280 -800`: `message` changed from `mp3 play n3sp02-d\n` to `music n3sp02-d\n`
  - `trigger_command` at `-928 -1280 -800`: `message` changed from `mp3 stop\n` to `music_stop`
- **`nesp09`**: two spawners have the right names, which makes 100% kills possible
  - `func_spawn_small` at `3264 1184 -1696`: `targetname` changed from `t4` to `bane4`
  - `func_spawn_small` at `2624 1312 -1696`: `targetname` changed from `t2` to `bane2`
- **`nsoe1`**: removes an ogre that never spawns, which makes 100% kills possible
  - removed `info_teleport_destination` at `576 -128 64`
  - removed `monster_ogre` at `1408 -960 -992`
  - removed `trigger_teleport` `*22`
- **`partc`**: removes soldiers from an area you can't reach, which makes 100% kills possible
  - removed 8 `monster_army` at `-128 -3216 -64`, `-16 -3216 -63`, `-144 -3344 -63`, `-16 -3360 -63`, `-112 -3472 -63`, `0 -3456 -63`, `-112 -3616 -63` and `0 -3648 -63`
- **`pdsp2`**: moves a scrag inside the level, which makes 100% kills possible, and an ogre out of the way of a door that killed it
  - `monster_wizard`: moved from `2256 -344 1664` to `2256 -344 1564`
  - `monster_ogre_marksman` `tr_35d`: moved from `720 -1160 -216` to `920 -1160 -216`
- **`pg3`**: two vores now teleport in, which makes 100% kills possible
  - `trigger_teleport` `*39` and `*40`: `targetname` changed from `idoor1` to `idoor`
- **`plow_bass`**: fixes an object error, and centers the cores in the three power cubes
  - `path_corner`: moved from `872 365 -44` to `874 362 -44`, from `872 365 -48` to `874 362 -48`, from `952 251 -44` to `956 244 -44`, from `952 251 -48` to `956 244 -48` and from `934 299 8` to `934 286 8`
  - `path_corner` `powercubehigh`: moved from `934 299 12` to `934 286 12`, `target` changed from `powercubelow` to `powercubelow2`, `targetname` changed from `powercubehigh` to `powercubehigh2`
- **`pocket_bf`**: fixes z-fighting between the raised quad door and the wall
  - `func_door` `*4`: `origin` set to `0.125 0 0`
- **`pow`**: removes entities the mod doesn't support, which fixes object errors
  - removed 3 `func_xwall` `*8`, `*9` and `*16`
- **`q1gorge`**: moves a scrag inside the level, which makes 100% kills possible
  - `monster_wizard`: moved from `-1472 -128 -32` to `-1472 -512 -32`
- **`rayexpo3`**: fixes z-fighting between the raised door and the slime surface
  - `func_door` `*3`: `lip` changed from `16` to `15`
- **`rc1`**: the player no longer starts stuck, and neither does the shambler in the gold key room
  - `info_player_start`: moved from `-80 144 48` to `-80 144 40`
  - `info_teleport_destination` `gkey-a`: moved from `976 -352 -480` to `976 -352 -490`
- **`rc3`**: taking the red armor now teleports in a fiend, which makes 100% kills possible
  - `item_armorInv` at `1088 -640 40`: `target` set to `a4t`
- **`retrojam6_dumptruck_ds_revised`**: removes four scrags outside the level, which makes 100% kills possible, and a teleport destination without a name
  - removed `info_teleport_destination` at `1144 256 540`
  - removed 4 `monster_wizard` at `-912 2912 568`, `-992 2912 568`, `-1072 2912 568` and `-1152 2912 568`
- **`retrojam6_mukor`**: the second secret is no longer empty
  - `item_artifact_invisibility`: moved from `463 608 256` to `463 608 356`
- **`sadlark7`**: a hell knight can teleport in, and monsters no longer get stuck in a ceiling, which makes 100% kills possible
  - `info_teleport_destination` `mon6des`: moved from `-224 212 396` to `-224 212 390`
  - `monster_hell_knight` at `808 -1896 276`: `target` `p13` removed
- **`sanct`**: a shambler that can't teleport in is gone on normal, which makes 100% kills possible
  - `monster_shambler` at `-616 784 208`: `spawnflags` changed from `256` to `768`
- **`sgc3`**: the fourth secret counts without walking backwards
  - `trigger_secret` `*88`: `angle` `183` removed
- **`sludge1`**: removes ogres that never spawn, which makes 100% kills possible, and a weapon the mod doesn't support
  - removed `weapon_laser_cannon` at `1728 2368 -1024`
  - removed 5 `monster_ogre` at `-128 1840 344`, `-32 1856 344`, `-224 1856 344`, `112 1680 344` and `-352 1680 344`
- **`sm100_zwiffle`**: the player no longer starts stuck
  - `info_player_start`: moved from `256 64 -32` to `256 64 -40`
- **`sm196_artistical`**: removes an unfinished teleporter
  - removed `trigger_teleport` `*8`
- **`sm212_naitelveni`**: a knight no longer stops the grenade launcher from spawning
  - `monster_knight`: moved from `576 1456 56` to `616 1416 56`
- **`sm26_amrik`**: moves a spawn inside the level, which makes 100% kills possible
  - `monster_tarbaby`: moved from `-48 -288 -272` to `-48 -288 -172`
- **`sm26_necros`**: a "door" no longer pushes a shambler into the lava
  - `func_door` `*13`: `lip` changed from `-10000` to `10000`
- **`sm27_bear`**: a zombie no longer blocks a door
  - `monster_zombie`: moved from `464 256 40` to `448 256 40`
- **`sm27_than`**: moves two soldiers inside the level, which makes 100% kills possible
  - `monster_army`: moved from `896 208 -288` to `896 208 -104` and from `960 240 -288` to `960 240 -104`
- **`sm44_ewerd`**: the nailgun now spawns
  - `weapon_nailgun`: moved from `528 416 192` to `480 416 192`
- **`sm44_ray`**: the first door can be opened again, so you can't get blocked, and its parts move together
  - `func_door` `*1`: `wait` `4` removed, `lip` `8` removed, `dmg` `0` removed, `health` `0` removed
  - `trigger_once` `*3`: `classname` changed from `trigger_once` to `trigger_multiple`
- **`sm45_ray`**: a moving crate is drawn where you collide with it
  - `func_train` `*30`: `angle` `-1` removed
- **`sm51_fat`**: a secret is no longer empty
  - `item_shells`: moved from `528 -1504 448` to `528 -1516 448`
- **`sm57_pulsar_se`**: removes three fiends that never teleport in on easy and normal, which makes 100% kills possible
  - `monster_demon1` at `1616 -304 96`, `1712 -304 96` and `1824 -304 96`: `spawnflags` set to `768`
- **`sm58_rpg1`**: the zombie traps work, which makes 100% kills possible
  - `func_door` `*9`, `*12`, `*19`, `*20`, `*21`, `*22`, `*23`, `*28`, `*29`, `*30`, `*31` and `*32`: `speed` changed from `2048` to `256`
- **`sm67_xen`**: moves two hell knights inside the level, which makes 100% kills possible
  - `monster_hell_knight`: moved from `-704 32 96` to `-704 -32 96` and from `-800 32 96` to `-800 -144 96`
- **`sm72_zwiffle`**: a hell knight is no longer stuck
  - `monster_hell_knight`: moved from `1368 -440 -160` to `1368 -440 -32`
- **`sm74_necros`**: fixes re-entering the map from its exit
  - `trigger_changelevel` `*28`: `map` changed from `ne_rerun_q1` to `sm74_necros`
- **`sm98_zwiffle`**: the secret shortcut works
  - `func_door` `*1`: `angle` set to `-1`, `lip` set to `64`
  - `trigger_multiple` `*2`: `delay` changed from `12` to `1`
  - `light` at `128 384 128`: `targetname` `Vore3` removed
  - `info_teleport_destination` at `128 384 128`: `targetname` set to `Vore3`
- **`smejjam_myki`**: removes scrags that never spawn on easy, which makes 100% kills possible
  - `monster_wizard` at `-1134.43 -253.282 296` and `-1177.57 -100.862 328`: `spawnflags` changed from `144` to `400`
- **`soe1m3`**: fixes the line break in a hint
  - `trigger_secret` `*60`: `/n` changed to `\n` in `message`
- **`soe1m4`**: removes a scrag that never spawns, which makes 100% kills possible on normal
  - `monster_wizard` at `1776 -2752 88`: `spawnflags` changed from `3072` to `3840`
- **`soe2m2`**: the gold key monsters now spawn, which makes 100% kills possible
  - `item_key2` at `1168 -2088 376`: `target` changed from `gkey1` to `gkey`
  - `func_door` `*53`: `targetname` changed from `gkey1` to `gkey`
- **`soe2m5`**: moves a scrag inside the level, makes monsters spawn after the dragon dies, and removes two spawners without a name, which makes 100% kills possible
  - `monster_wizard`: moved from `2616 256 296` to `2616 256 206`
  - `func_spawn` at `2752 -1312 408`: `target` set to `dragon`
  - removed 2 `func_spawn` at `800 -56 176` and `800 80 152`
- **`soe2m7`**: fixes the position of a secret ring of shadows
  - `item_artifact_invisibility`: moved from `-1440 3520 -544` to `-1440 3520 -524`
- **`sop1`**: silver key elevator is drawn in the right place
  - `func_train` `*32`: `angle` `-1` removed
- **`start`**: the `start` map of dknights: nightmare can be selected, and an unknown entity is gone
  - `trigger_setskill` `*11`: `message` changed from `2` to `3`, `model` changed from `*11` to `*12`
  - `trigger_teleport` `*12`: `model` changed from `*12` to `*11`
  - removed `ds` at `528 0 108`
- **`unf2`**: the first and second secrets are no longer empty
  - `item_health`: moved from `-416 1344 152` to `-416 1324 152`
  - `item_cells`: moved from `-336 1344 152` to `-336 1324 152` and from `944 1168 -688` to `924 1148 -688`
  - `item_rockets`: moved from `-496 1344 152` to `-496 1324 152` and from `1008 1104 -688` to `988 1084 -688`
  - `item_bolts`: moved from `976 1136 -688` to `956 1116 -688`
- **`unf3`**: removes gremlins that never spawn, which makes 100% kills possible
  - removed 6 `monster_gremlin` at `2496 -1728 -1304`, `2368 -1600 -1304`, `2496 -1600 -1304`, `1664 2432 -1432`, `1664 2304 -1432` and `1536 2432 -1432`
- **`wrath_of_ahnki`**: removes monsters that never teleport in and what belongs to them, which makes 100% kills possible
  - removed 2 `info_teleport_destination` at `-55 -186 26` and `121 533 104`
  - removed `trigger_relay` at `-67 -869 800`
  - removed 10 `trigger_teleport` `*210`, `*211`, `*212`, `*213`, `*214`, `*215`, `*216`, `*217`, `*219` and `*220`
  - removed 2 `monster_demon1` at `-199 -811 747` and `-71 -891 745`
  - removed 2 `monster_hell_knight` at `-183 -643 744` and `-55 -659 744`
  - removed 2 `monster_wizard` at `41 -863 745` and `197 -651 744`
  - removed 2 `monster_knight` at `225 -755 744` and `233 -847 746`
  - removed `monster_ogre` at `57 -659 744`
  - removed `monster_shambler` at `-71 -771 744`
- **`xarena3`**: fixes z-fighting between the open trapdoor and the floor
  - `func_door` `*12`: `origin` set to `0 0 -0.125`
- **`xmasjam_pritchard`**: the map works, with slashes corrected in model and sound paths
  - `misc_model` at `144 -544 880` and `148 -224 593`: `mdl` changed from `progs\\xmasjam\\pritchard_chair.mdl` to `progs/xmasjam/pritchard_chair.mdl`
  - `func_train` `*1224` and `*1225`: `noise` changed from `misc\\rumbleoff.wav` to `misc/rumbleoff.wav`, `noise1` changed from `misc\\rumbleloop.wav` to `misc/rumbleloop.wav`

## Build

    python3 build.py

This checks the syntax of every file in `maps/` and writes both paks.

## Finding more z-fighting

    python3 find_zfight.py path/to/id1
    python3 find_zfight.py path/to/id1 --map dm2 --csv out.csv

This reads the maps in a game folder, loose or in a `.pak`, and lists doors, lifts,
trains and other brush entities that overlap a wall or each other where they come
to rest. It uses your external `.ent` files unless you add `--no-ents`.

It reports more than you can see in the game, so check each result before fixing
it. Most results end with a `setpos` command that takes you to the spot in QSS-M
with `deathmatch 0`; you may have to open the door first. Rotating entities and
flicker that only shows during movement are not checked.

## License

quakespasm-exp is distributed under the GPL, version 2 or later; see `LICENSE.txt`.
