# Art archive

Retired art kept as a backup (user, Dec 22 04:04). Nothing here ships:
the release zip only takes the top-level `Aether*` folders, so this
folder never goes into AetherAddons.zip. Nothing in game loads it.

Each folder is named for the date it was retired and the release the
art last shipped in.

| Folder | File | What it was |
|---|---|---|
| 2026-12-22_Frames-1.26.0 | liq_blood.tga | The first blood vial (take C band, long empty glass cap); replaced in 1.26.1 by a shorter-ended vial |
| 2026-12-22_Frames-1.26.0 | liq_air.tga | Air pockets over the blood; dropped in 1.26.1 |
| 2026-12-22_Frames-1.26.1 | thr_fire.tga | The aggro flame ring with tips 22% past the rim; 1.27.0 trims them to 10% |
| 2026-12-22_Frames-1.26.1 | badge_coin.tga | The gold coin level badge; replaced by the hex badges in 1.27.0 |
| 2026-12-22_cleanup | chev58_left_dark.tga, chev58_left_gold3d.tga | AetherItemID's tooltip chevrons; never drawn since its stat lines went gold (Nov 27) |
| 2026-12-22_cleanup | aether_logo.tga | The first Aether logo; the wisp replaced it (Dec 8) |
| 2026-12-22_cleanup | mm_ring_outside.tga | A minimap ring layer nothing loaded after the Dec 18 corona |
| 2026-12-22_AetherFrames-1.27.3 | liq_glass.tga | The liquid bars' glass with a hard white sheen near the top; it read as the bar's border. 1.27.4: a soft reflection lower down (option C) |
| 2026-12-22_AetherFrames-1.27.4 | liq_ends.tga | The 32 ending frames as one atlas for the power bars' mask, stepped by texture coordinates; in game the masks did not follow the coordinates and the bars went blank (user 10:02). 1.27.5 goes back to the 64 single files (one mask object each) |
| 2026-12-22_AetherFrames-1.27.5 | badge_rim, medal_ring, class_* (9), face_happy, face_neutral, face_sad | The 64-px flat medallion art (dark disc, thin gold ring, flat glyph; flat happiness faces). 1.28.0 redraws them at 128 px to match the hex badges (tools/gen_medal_art.py); badge_rim and medal_ring retire, the rest are replaced under the same names |
| 2026-12-23_AetherFrames-1.28.0 | crest80_blue.tga, crest58_blue.tga | The thin colored ring round the portraits. 1.28.0 replaced it with the water ring but only made it invisible; coloring it for a mob's level made it show again on the target and target of target. The fix removes it |
| 2026-12-23_AetherCoords-1.9.8 | mq_shield.tga, zl_axe_gray/green/gold/red.tga | The flat quest shield with crossed swords, and the runed iron zone axes beside it. 1.10.0 joins them: a shield with crossed axes and a flag in the level color, and small war banners (zm_*.tga, tools/gen_zone_banners.py) |
| 2026-12-23_AetherHub-1.63.0 | zm_banner_a/h_gray/green/gold/red.tga | Small war banners for zones without quests; read as a second kind of shield. 1.11.0 uses the same shield, blank and smaller |
| 2026-12-23_AetherFrames-1.28.2 | mark_wings, mark_upright, mark_crown | The gold wings, feather, and crown that marked elites and rares. 1.29.0 puts a sculpted skull and crossbones on top of the circle instead (mark_elite, mark_rare, mark_rareelite, mark_boss, mark_rareglow; tools/gen_unit_marks.py) |
| 2026-12-28_AetherSkins-1.30.0 | br_back, br_water, br_wave, br_bubble | The first breath bubble: a bubble of air that floods from below. 1.31.0 looks up at the surface instead (mock/breath_lookup.py, L1). Its code is in tools/gen_breath_art.py and AetherSkins_Breath.lua at commit 1e04427 |
| 2026-12-28_AetherCoords-1.12.1 | zm_shield_a_*, zm_shield_h_* | The flat zone shields with crossed axes and a flag (Dec 23). 1.13.0 has realistic ones with banners in the wind; zm_shield_* are now their still pictures for the Legend. Made by tools/gen_zone_banners.py, in the repo until commit 8d19042 |
| 2026-12-30_AetherSkins-1.31.2 | mm_cloud_storm, _e, _l1..4, _e_l1..4 | Rain's storm clouds as one scrolling sheet under round masks: too fast, squeezed to half width, purple beside the mist, and cut off along a visible circle. 1.32.0 has separate clouds that form and come apart (mm_storm_*, tools/gen_storm_clouds.py) |
| 2026-12-30_AetherSkins-1.33.0 | mm_storm_<0-2>_l1..4 | The storm clouds' four light coats in slate (1.32.0): "uniformly gray". 1.33.0 has two with sunk middle tones (_r, _l) over a near-black body, and small ones for lightning (_n1..4) |
