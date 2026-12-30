-- Walking crossings between zones in WoW Forever (the directions' zone
-- exits, Dec 4). { zoneA, x, y, zoneB, x, y } in map coordinates (0-100),
-- either direction. Zones are uiMapIDs, or names for Forever's new zones
-- (looked up in the game). Only zone A's spot given (zone B's x, y left
-- out): the same spot is used on both sides of the border. 0, 0 on both
-- sides: an open border, cross anywhere along it. mobs = N: the mobs along
-- it are level N and up; below that, the directions use it only when no
-- other way joins the zones, and the step says "(mobs N+)".
-- Crossings you actually walk are recorded (AetherLedgerDB.crossings) and
-- take the place of these.
--
-- Sources (Dec 4, user asked for WoW Forever coordinates, not Classic):
--   [H]  wowhandbook.com/how-to-get-to (WoW Forever routes)
--   [W]  Wowhead, Explore Azeroth coordinates for WoW Forever (datamined
--        area centres; used to confirm)
--   [Q]  foreverquestlog.com, The Algaz Gauntlet objective
--   [Y]  Mount Hyjal: conquestcapped.com, bytetavern.com, epiccarry.com,
--        expcarry.com (all agree)
--   [R]  wowforeveratlas.com Riverglades guide
--   [U]  the user's own checks in game (Hillsbrad, Dec 4 13:50-13:57;
--        Scalding Ridge mobs 40+, Dec 14 12:06; Dun Algaz, Dec 16 08:08)
--   [F]  ForeverDB's walking map of the world (ForeverDB_Nav, GPL-3.0) and area
--        table (Dec 14: Scalding Ridge)
--   [C]  Carbonite Classic Data/ZoneConnections.lua (GPLv3, DATA_NOTICE):
--        kept only where a Forever source agrees, or both zones are ones
--        Carbonite gets right. Dropped: its points in Hillsbrad, the
--        Barrens, Silverpine, Arathi and Stormwind, which don't match the
--        Forever maps (Hillsbrad 69, 70 is open farmland; Barrens 43, 25
--        is nowhere near Ashenvale).
--   [G]  walked in WoW Forever by the user's characters and recorded by Ledger
--        (Dec 24): the exact border, both sides
--   [M]  read off the Forever map in the user's screenshots (Dec 24 09:15)
--   [L]  Leatrix Maps 1.60.36 through bytetavern.com's Riverglades guide
--
-- Zones cut in two by mountains: along a line { y, x } (0-100, y going down),
-- everything east of it is a place of its own. The directions never walk
-- from one part to the other inside the zone (Dec 24 08:58: Redridge Pass's
-- road can't be reached from the rest of Redridge).
AetherLedger_Pieces = {
    [1433] = { { 0, 56 }, { 20, 60 }, { 25, 65.5 }, { 33, 82 }, { 45, 83 }, { 58, 84.5 }, { 62, 90 }, { 70, 91 }, { 100, 91 } },
}
AetherLedger_Exits = {
    -- Eastern Kingdoms
    { 1437, 55.8, 91.3, 1432, 25.5, 9.7 },          -- Dun Algaz: Wetlands <-> Loch Modan [U: Dec 16 08:08, at the
                                                     -- border; was 53.97, 70.33 from [Q], a quest objective, not the border]
    { 1437, 51.5, 8.0, 1417, 45.9, 93.1 },          -- Thandol Span: Wetlands <-> Arathi [H][W: 44, 91]
    { 1424, 82.6, 56.2, 1417, 19.8, 29.1 },         -- Thoradin's Wall: Hillsbrad <-> Arathi [U][H]
    { 1424, 5.1, 38.8, 1421 },                      -- Hillsbrad -> Silverpine, north fork [U]
    { 1424, 5.2, 42.5, 1421 },                      -- Hillsbrad -> Silverpine, south fork [U]
    { 1424, 53.5, 5.8, 1416 },                      -- Hillsbrad -> Alterac, north of Tarren Mill [U]
    { 1424, 84.5, 30.2, 1425, 9.66, 55.77 },        -- the pass NE of Durnholde to the Hinterlands (a corner of Alterac) [U][C]
    { 1421, 56.6, 10.5, 1420 },                     -- Silverpine -> Tirisfal, Malden's Orchard [H]
    { 1458, 66.17, 0.6, 1420, 61.85, 65.04 },       -- Undercity <-> Tirisfal [G]
    { 1420, 84.09, 70.49, 1422, 28.62, 57.46 },     -- The Bulwark: Tirisfal <-> Western Plaguelands [C]
    { 1423, 8.82, 66.22, 1422, 69.67, 50.24 },      -- Western <-> Eastern Plaguelands [C]
    { 1425, 24.94, 45.71, 1422, 65.48, 88.64 },     -- Hinterlands <-> Western Plaguelands [C]
    { 1425, 26.2, 69.5, 1417 },                     -- Hinterlands -> Arathi [C, Hinterlands side]
    { 1432, 47.5, 72.8, 1418, 48.2, 6.5 },          -- Loch Modan <-> Badlands [C][H: Badlands 48.2, 6.5]
    { 1432, 16.43, 58.51, 1426, 86.23, 51.29 },     -- Loch Modan <-> Dun Morogh, south gate [G]
    { 1432, 13.17, 22.14, 1426, 84.41, 31.05 },     -- Loch Modan <-> Dun Morogh, north gate [G]
    { 1455, 15.22, 85.65, 1426, 53.47, 34.91 },     -- Ironforge <-> Dun Morogh [G]
    { 1427, 72.4, 55.6, 1418, 9, 51.6 },            -- Searing Gorge <-> Badlands [C]
    { 1427, 33.6, 77.9, 1428, 23.4, 49.1 },         -- Searing Gorge <-> Burning Steppes [C]
    { 1433, 40.5, 6, 1428 },                        -- Redridge -> Burning Steppes, the road's top end [M]
    { 1429, 94.15, 72.34, 1433, 2.52, 71.74 },      -- Elwynn <-> Redridge [G]
    { 1431, 93.75, 11.43, 1433 },                   -- Duskwood -> Redridge: about 6, 93 there, where the road leaves the
                                                     -- map [C, Duskwood side][M]; was 16.4, 67 (user Dec 24 09:15: "out of place")
    { 1429, 32.05, 49.24, 1453, 74.69, 93.29 },     -- Elwynn <-> Stormwind [G]
    { 1429, 0, 0, 1436, 0, 0 },                     -- Elwynn | Westfall: open border [C]
    { 1429, 0, 0, 1431, 0, 0 },                     -- Elwynn | Duskwood: open border [C]
    { 1431, 0, 0, 1436, 0, 0 },                     -- Duskwood | Westfall: open border [C]
    { 1434, 40.63, 3.14, 1431, 44.56, 87.9 },       -- Stranglethorn <-> Duskwood [G]
    { 1431, 91.3, 41.62, 1430, 32.08, 35.97 },      -- Duskwood <-> Deadwind Pass [G]
    { 1430, 58.29, 41.44, 1435, 5.84, 60.78 },      -- Deadwind Pass <-> Swamp of Sorrows [C]
    { 1419, 49.2, 8.3, 1435, 38.5, 60.5 },          -- Blasted Lands <-> Swamp of Sorrows [C]
    { "Riverglades", 32.1, 29.9, 1418 },            -- Twilight's Shroud pass: Riverglades -> Badlands [R]
    { "Riverglades", 16.02, 68.43, 1433, 45.35, 7.48 },  -- Blackrock Pass: Riverglades <-> Redridge [G]
    -- Redridge Pass (user Dec 24 08:42: "Is there no path south from Redridge mountains to the
    -- Swamp of Sorrows?"): its road is a strip of its own (AetherLedger_Pieces).
    { "Riverglades", 25.43, 73.11, 1433, 66.56, 17.98 }, -- its north end [G, Dec 24 09:08]
    { 1433, 96.5, 70.1, 1435 },                     -- its south end, into the Swamp of Sorrows [L][M]
    -- Kalimdor
    { 1413, 61.1, 21.3, 1411 },                     -- Far Watch Post: Barrens -> Durotar [H]
    { 1413, 48.27, 4.14, 1440, 68.82, 86.81 },      -- Mor'shan Rampart: Barrens <-> Ashenvale [G]
    { 1413, 44.31, 92.26, 1441, 32.52, 22.4 },      -- The Great Lift: Barrens <-> Thousand Needles [G]
    { 1445, 28.47, 47.24, 1413, 50.21, 78.43 },     -- Dustwallow <-> Barrens [G]
    { 1442, 83.51, 97.51, 1413, 34.12, 27.73 },     -- Stonetalon <-> Barrens [G]
    { 1454, 25, 66.8, 1413 },                       -- Orgrimmar west gate -> Barrens [C, Orgrimmar side]
    { 1411, 45.58, 12.14, 1454, 49.27, 95.01 },     -- Durotar <-> Orgrimmar [G]
    { 1454, 75.8, 2.7, 1447, 27.3, 76.2 },          -- Orgrimmar <-> Azshara [C]
    { 1439, 44.39, 96.17, 1440, 28.91, 14.1 },      -- Darkshore <-> Ashenvale [G]
    { 1440, 42.23, 71.11, 1442, 81.48, 30.14 },     -- Ashenvale <-> Stonetalon [G]
    { 1440, 55.8, 31.6, 1448, 54.6, 89.7 },         -- Ashenvale <-> Felwood [C]
    { 1440, 94.56, 47.6, 1447, 9.1, 71.1 },         -- Ashenvale <-> Azshara [C]
    { 1448, 65.0, 8.0, 1450, 35.77, 72.2 },         -- Timbermaw Hold: Felwood <-> Moonglade [H][C]
    { 1448, 65.0, 8.0, 1452, 21.3, 46.3 },          -- Timbermaw Hold: Felwood <-> Winterspring [H][C]
    { 1450, 35.77, 72.2, 1452, 21.3, 46.3 },        -- Moonglade <-> Winterspring, through the tunnel [C]
    { 1452, 50.2, 83.1, "Mount Hyjal", 84.7, 73.3 },  -- Darkwhisper Gorge tunnel: Winterspring <-> Mount Hyjal [Y]
    { 1443, 54.15, 2.92, 1442, 29.68, 78.24 },      -- Desolace <-> Stonetalon [G]
    { 1443, 40.91, 90.72, 1444, 45.45, 2.82 },      -- Desolace <-> Feralas [C]
    { "Shen'dralas", 21.2, 22.4, 1443 },            -- Valley of Bones: Shen'dralas -> Desolace [H]
    { 1444, 89.77, 45.64, 1441, 8.35, 17.43 },      -- Thalanaar gate: Feralas <-> Thousand Needles [G]
    { 1446, 50.7, 25.4, 1441, 74.4, 93 },           -- Tanaris <-> Thousand Needles [C]
    { 1445, 66.8, 68.5, 1441, 89.5, 43.1, mobs = 40 }, -- Scalding Ridge: Dustwallow <-> Thousand Needles [F][U: mobs 40+]
    -- Forever's trail (user Dec 14 11:54, a source he found): ForeverDB's area table has
    -- Scalding Ridge (17052, in Thousand Needles); the walking map goes from Theramore down
    -- the coast, climbs at Dustwallow 66.8, 68.5, runs along the ridge east of Thousand
    -- Needles (about 120 yd up) and comes down onto the mesas at Thousand Needles 89.5,
    -- 43.1 (a steep way down to the canyon floor near 64, 46). It replaces Carbonite's
    -- Dustwallow 42.4, 77.6 <-> 73, 48.2 [C], which led nowhere (Dec 14 11:48).
    { 1446, 28.2, 57.2, 1449, 71.44, 77.23 },       -- Tanaris <-> Un'Goro [C]
    { 1449, 29.43, 22.42, 1451, 83.68, 14.26 },     -- Un'Goro <-> Silithus [C]
    { 1438, 35.67, 54.33, 1457, 88.49, 35.53 },     -- Teldrassil <-> Darnassus [G]
    -- Forever's Mulgore map is bigger (6154 x 4102 yards, Classic 5138 x 3425), so Classic
    -- positions on it are 300-400 yards off: these lifts were [C]'s until Dec 30. Turned into
    -- Forever's map, [C]'s spots are within 60 yards of these.
    { 1412, 38.53, 40.65, 1456, 38.81, 78.77 },     -- Mulgore <-> Thunder Bluff, south lifts [G]
    { 1412, 35.91, 36.18, 1456, 24.03, 52.81 },     -- [G]
    { 1412, 41.84, 30.01, 1456, 58.46, 16.92 },     -- north lifts [G]
    { 1412, 40.46, 29.24, 1456, 50.52, 12.41 },     -- [G]
    { 1413, 41.7, 58.8, 1412 },                     -- west of Camp Taurajo: Barrens -> Mulgore (user Dec 30 12:49: "exit to
                                                     -- mulgore not marked on map"). Guides' Mulgore 71, 61 (Classic's map) as a
                                                     -- Barrens spot, where the Forever map draws the road [M]
    { 1412, 41.33, 12.68, 1442, 67.87, 97.33 },     -- the north pass by Skywatcher Plateau: Mulgore <-> Stonetalon [G]
}
