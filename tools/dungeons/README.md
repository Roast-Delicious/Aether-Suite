# Dungeon maps and boss lists (AetherLedger 1.27.0)

Builds `AetherLedger/AetherLedger_DungeonData.lua` and `AetherLedger/Media/dungeon_<id>.tga`.

Sources (each in its own folder outside the repo):

    git clone --depth 1 https://github.com/foreverfraddons/forever-db /tmp/src/fdb
    git clone --depth 1 --filter=blob:none --sparse https://github.com/ATTWoWAddon/AllTheThings /tmp/src/att
    (cd /tmp/src/att && git sparse-checkout set --no-cone '/.contrib/.db/forever/dungeons & raids/')

Then, from this folder:

    python3 -I att_bosses.py "/tmp/src/att/.contrib/.db/forever/dungeons & raids" /tmp/src/fdb/ForeverDB /tmp/bosses.json
    python3 -I gen_dungeon_maps.py /tmp/src/fdb ../.. /tmp/bosses.json
    python3 -I gen_dungeon_art.py          # markers, check, chevron (only when they change)

- `att_bosses.py`: bosses per dungeon from ATT (MIT): `e(...)` encounters and `n(<npc>)` entries
  outside quest/vendor/rare/treasure headers, wings from `*_HEADER` blocks. Names and levels from
  ForeverDB's npc table (the game's spelling). `NOT_BOSSES` drops adds, quest NPCs and objects ATT
  files beside the bosses (checked by hand, Dec 14).
- `gen_dungeon_maps.py`: for each dungeon in `MAPS` (only Wailing Caverns so far): decodes
  ForeverDB_Nav_Instances (`navdec.py`, a port of forever-db's tools/navmesh/NavMesh_reference.lua),
  keeps the floor reachable from the entrance (minus `skip`), adds `links` the mesh lost (found by a
  gap check between the parts), draws the flat art (floors by height, water below `water`, wall lips),
  and builds the path network: walking paths (A*, then straightened where a straight line stays on
  the floor at the floor's height) between every pair of spots, joined where they meet.
- Adding a dungeon: give it an entry in `MAPS` with its entrance (`start`), boss `spots` (ForeverDB
  `spwz`, `["c<npc>"]={{map,x,y,z,...}}`), the route `order`, and check the art by eye.
