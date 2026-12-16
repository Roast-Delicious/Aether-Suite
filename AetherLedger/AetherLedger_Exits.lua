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
    { 1458, 66.01, 36.85, 1420, 61.86, 64.95 },     -- Undercity <-> Tirisfal [C]
    { 1420, 84.09, 70.49, 1422, 28.62, 57.46 },     -- The Bulwark: Tirisfal <-> Western Plaguelands [C]
    { 1423, 8.82, 66.22, 1422, 69.67, 50.24 },      -- Western <-> Eastern Plaguelands [C]
    { 1425, 24.94, 45.71, 1422, 65.48, 88.64 },     -- Hinterlands <-> Western Plaguelands [C]
    { 1425, 26.2, 69.5, 1417 },                     -- Hinterlands -> Arathi [C, Hinterlands side]
    { 1432, 47.5, 72.8, 1418, 48.2, 6.5 },          -- Loch Modan <-> Badlands [C][H: Badlands 48.2, 6.5]
    { 1432, 19.61, 62.81, 1426, 89.3, 51.8 },       -- Loch Modan <-> Dun Morogh, south gate [C]
    { 1432, 19.23, 17.21, 1426, 88.3, 41.2 },       -- Loch Modan <-> Dun Morogh, north gate [C]
    { 1455, 21.62, 77.79, 1426, 54.8, 39.8 },       -- Ironforge <-> Dun Morogh [C]
    { 1427, 72.4, 55.6, 1418, 9, 51.6 },            -- Searing Gorge <-> Badlands [C]
    { 1427, 33.6, 77.9, 1428, 23.4, 49.1 },         -- Searing Gorge <-> Burning Steppes [C]
    { 1433, 42.1, 18.8, 1428, 65.7, 65 },           -- Redridge <-> Burning Steppes [C]
    { 1429, 91.8, 72.9, 1433, 14.6, 63.7 },         -- Elwynn <-> Redridge [C]
    { 1431, 93.75, 11.43, 1433, 16.4, 67 },         -- Duskwood <-> Redridge [C]
    { 1429, 32.33, 49.86, 1453 },                   -- Elwynn -> Stormwind [C, Elwynn side]
    { 1429, 0, 0, 1436, 0, 0 },                     -- Elwynn | Westfall: open border [C]
    { 1429, 0, 0, 1431, 0, 0 },                     -- Elwynn | Duskwood: open border [C]
    { 1431, 0, 0, 1436, 0, 0 },                     -- Duskwood | Westfall: open border [C]
    { 1434, 49.9, 17.2, 1431, 44.9, 79.2 },         -- Stranglethorn <-> Duskwood [C]
    { 1431, 89.88, 41.25, 1430, 33.05, 35.96 },     -- Duskwood <-> Deadwind Pass [C]
    { 1430, 58.29, 41.44, 1435, 5.84, 60.78 },      -- Deadwind Pass <-> Swamp of Sorrows [C]
    { 1419, 49.2, 8.3, 1435, 38.5, 60.5 },          -- Blasted Lands <-> Swamp of Sorrows [C]
    { "Riverglades", 32.1, 29.9, 1418 },            -- Twilight's Shroud pass: Riverglades -> Badlands [R]
    { "Riverglades", 15.7, 69.2, 1433 },            -- Blackrock Pass: Riverglades -> Redridge [R]
    -- Kalimdor
    { 1413, 61.1, 21.3, 1411 },                     -- Far Watch Post: Barrens -> Durotar [H]
    { 1413, 47.9, 6.7, 1440, 68.63, 86.25 },        -- Mor'shan Rampart: Barrens <-> Ashenvale [H][C, Ashenvale side]
    { 1413, 44.0, 91.9, 1441, 31.7, 23.7 },         -- The Great Lift: Barrens <-> Thousand Needles [H][W: 32.2, 23.3]
    { 1445, 29.7, 47.1, 1413 },                     -- Dustwallow -> Barrens [C, Dustwallow side]
    { 1442, 78.5, 91.9, 1413 },                     -- Stonetalon -> Barrens [C, Stonetalon side]
    { 1454, 25, 66.8, 1413 },                       -- Orgrimmar west gate -> Barrens [C, Orgrimmar side]
    { 1411, 45.54, 12.28, 1454, 52.49, 84.4 },      -- Durotar <-> Orgrimmar [C]
    { 1454, 75.8, 2.7, 1447, 27.3, 76.2 },          -- Orgrimmar <-> Azshara [C]
    { 1439, 45, 92.5, 1440, 29.4, 15.8 },           -- Darkshore <-> Ashenvale [C]
    { 1440, 36.7, 72.9, 1442, 73.3, 42.8 },         -- Ashenvale <-> Stonetalon [C]
    { 1440, 55.8, 31.6, 1448, 54.6, 89.7 },         -- Ashenvale <-> Felwood [C]
    { 1440, 94.56, 47.6, 1447, 9.1, 71.1 },         -- Ashenvale <-> Azshara [C]
    { 1448, 65.0, 8.0, 1450, 35.77, 72.2 },         -- Timbermaw Hold: Felwood <-> Moonglade [H][C]
    { 1448, 65.0, 8.0, 1452, 21.3, 46.3 },          -- Timbermaw Hold: Felwood <-> Winterspring [H][C]
    { 1450, 35.77, 72.2, 1452, 21.3, 46.3 },        -- Moonglade <-> Winterspring, through the tunnel [C]
    { 1452, 50.2, 83.1, "Mount Hyjal", 84.7, 73.3 },  -- Darkwhisper Gorge tunnel: Winterspring <-> Mount Hyjal [Y]
    { 1443, 53.3, 5.9, 1442, 36.1, 74.9 },          -- Desolace <-> Stonetalon [C]
    { 1443, 40.91, 90.72, 1444, 45.45, 2.82 },      -- Desolace <-> Feralas [C]
    { "Shen'dralas", 21.2, 22.4, 1443 },            -- Valley of Bones: Shen'dralas -> Desolace [H]
    { 1444, 86.7, 42.8, 1441, 7.8, 17.9 },          -- Thalanaar gate: Feralas <-> Thousand Needles [C][H: 7.8, 17.9]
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
    { 1438, 39, 47.6, 1457, 71.5, 49.8 },           -- Teldrassil <-> Darnassus [C]
    { 1412, 37.59, 33.03, 1456, 35.69, 63.08 },     -- Mulgore <-> Thunder Bluff, lifts [C]
    { 1412, 34.59, 27.91, 1456, 35.69, 63.08 },
    { 1412, 38.97, 19.09, 1456, 51.17, 31.54 },
    { 1412, 42.13, 20.2, 1456, 51.17, 31.54 },
}
