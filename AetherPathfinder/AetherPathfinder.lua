-- ==========================================
-- AetherPathfinder - world map filters for service NPCs (WoW Forever 1.60.x)
-- Learns where trainers, merchants, stable masters and so on stand as you
-- meet them, then shows them as colored pins you can filter on the world map.
-- ==========================================

-- ==========================================
-- AETHER TEXT
-- ==========================================
-- The Aether text style, in Fira Sans (the unit frames' font; SIL Open Font
-- License, see AetherHub\Media\Fonts\FiraSans-OFL.txt). In windows: Regular
-- for text, SemiBold for the gold headings, with a soft shadow. Over the game
-- world (AetherFontWorld...): Bold with a thin black outline and a shadow, so
-- it reads on any background, faded or not. Each copies the Blizzard font it
-- stands in for (size, color), so layouts stay the same, except that the gold
-- ones use the Aether gold (a warm amber, 1, 0.69, 0) instead of Blizzard's
-- yellow. The files live in AetherHub\Media\Fonts; if one can't load,
-- Blizzard's font stays.
AETHER_FONT_DIR = AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-"
local function AetherFontFile(weight) return AETHER_FONT_DIR .. weight .. ".ttf" end

-- Sets a Fira font on a font object or font string; false if it didn't load.
local function AetherSetFont(obj, weight, size, outline)
    local ok, set = pcall(obj.SetFont, obj, AetherFontFile(weight), size, outline and "OUTLINE" or "")
    return ok and set ~= false
end

if CreateFont and not AetherFontHighlight then
    -- Fira's capitals are a little shorter than Friz Quadrata's at the same size.
    local SCALE = 1.05
    local function Make(name, base, weight, world, gold)
        local f = CreateFont(name)
        local src = _G[base]
        if src then f:CopyFontObject(src) end
        local file, size, flags = f:GetFont()
        size = size or 12
        if not AetherSetFont(f, weight, size * SCALE, world) and file then
            f:SetFont(file, size, flags or "")
        end
        f:SetShadowColor(0, 0, 0, world and 1 or 0.8)
        f:SetShadowOffset(1, -1)
        if gold then f:SetTextColor(1, 0.69, 0) end
    end
    for _, d in ipairs({
        { "AetherFontNormal",           "GameFontNormal",         "SemiBold", false, true },
        { "AetherFontNormalSmall",      "GameFontNormalSmall",    "SemiBold", false, true },
        { "AetherFontNormalLarge",      "GameFontNormalLarge",    "SemiBold", false, true },
        { "AetherFontNormalHuge",       "GameFontNormalHuge",     "SemiBold", false, true },
        { "AetherFontHighlight",        "GameFontHighlight",      "Regular" },
        { "AetherFontHighlightSmall",   "GameFontHighlightSmall", "Regular" },
        { "AetherFontDisable",          "GameFontDisable",        "Regular" },
        { "AetherFontDisableSmall",     "GameFontDisableSmall",   "Regular" },
        { "AetherFontWorldNormal",      "GameFontNormal",         "Bold", true, true },
        { "AetherFontWorldNormalSmall", "GameFontNormalSmall",    "Bold", true, true },
        { "AetherFontWorld",            "GameFontHighlight",      "Bold", true },
        { "AetherFontWorldSmall",       "GameFontHighlightSmall", "Bold", true },
    }) do Make(d[1], d[2], d[3], d[4], d[5]) end
end

local ADDON_NAME = ...

-- ==========================================
-- CATEGORIES
-- ==========================================
-- Each NPC is sorted by the subtitle under its name (e.g. "Hunter Trainer").
-- Keywords are matched in lowercase; the first matching category wins,
-- except Repair, which is added on top of any merchant category.

local PROFESSIONS = {
    "alchem", "blacksmith", "armorsmith", "weaponsmith", "enchant", "engineer",
    "herbalis", "leatherwork", "mining", "miner", "skinn", "tailor",
    "cook", "fishing", "fisherman", "first aid",
    -- Forever also has these (its profession window shows their icons), and
    -- some trainers are titled just "Profession Trainer" (Nov 27, starter island)
    "jewelcraft", "inscription", "scribe", "profession",
}

-- Classes, in the order the class dropdown lists them. "word" is how the class
-- appears in trainer titles ("Hunter Trainer").
local CLASS_LIST = {
    { token = "WARRIOR", word = "warrior" }, { token = "PALADIN", word = "paladin" },
    { token = "HUNTER",  word = "hunter" },  { token = "ROGUE",   word = "rogue" },
    { token = "PRIEST",  word = "priest" },  { token = "SHAMAN",  word = "shaman" },
    { token = "MAGE",    word = "mage" },    { token = "WARLOCK", word = "warlock" },
    { token = "DRUID",   word = "druid" },
}

-- Classes with a trainer of their own besides the class trainer.
local CLASS_PET = {
    HUNTER  = { word = "pet trainer",    label = "Pet Trainer" },
    WARLOCK = { word = "demon trainer",  label = "Demon Trainer" },
    MAGE    = { word = "portal trainer", label = "Portal Trainer" },
}

local CATEGORIES = {
    -- The two class filters follow the class chosen in the class dropdown.
    { keep = true, key = "mytrainer", label = "Class Trainer",    color = { 0.67, 0.83, 0.45 }, on = true },
    { keep = true, key = "classpet",  label = "Class Pet Trainer",color = { 0.40, 0.90, 0.70 }, on = true },
    { keep = true, key = "stable",  label = "Stable Master",      color = { 0.85, 0.60, 0.30 }, on = true,
      words = { "stable master" } },
    { keep = true, key = "general", label = "General Goods",      color = { 1.00, 0.69, 0.00 }, on = true,
      words = { "general goods", "general supplies", "general store", "general trade",
                "trade goods", "trade supplies", "trade supplier", "tradesman" } },
    { keep = true, key = "ammo",    label = "Ammo / Bows / Guns", color = { 0.95, 0.45, 0.25 }, on = true,
      words = { "bow", "gun", "arrow", "ammunition", "fletcher" } },
    -- Only the ones who teach a weapon your class can use that you haven't
    -- learned yet (WEAPON_MASTERS below), so they drop off as you learn.
    { keep = true, key = "weapons", label = "Weapon Masters",     color = { 0.80, 0.80, 0.90 }, on = true,
      words = { "weapon master" } },
    { key = "food",    label = "Food & Drink",       color = { 0.95, 0.75, 0.55 }, on = false,
      words = { "food", "drink", "baker", "butcher", "fruit", "cheese", "meat", "bartender", "barmaid",
                -- Dec 22 (user 08:49: the wine merchant didn't come up in Find)
                "wine", "vintner", "merlot", "ale and", "beverage", "brew", "bread", "pie vendor",
                "ice cream", "treats", "mushroom", "fungus", "fish vendor", "fish merchant", "waitress", "chef" } },
    { keep = true, key = "inn",     label = "Innkeeper",          color = { 0.90, 0.45, 0.85 }, on = false,
      words = { "innkeeper" } },
    { keep = true, key = "flight",  label = "Flight Master",      color = { 0, 0, 0 }, on = true,
      -- Black marker: a white ring keeps it visible, and its name in menus
      -- and tooltips is written in light gray so it can be read.
      ring = { 1, 1, 1 }, text = { 0.85, 0.85, 0.85 },
      words = { "flight master", "wind rider", "gryphon master", "hippogryph master", "bat handler" },
      -- Elu, "Wind Rider Apprentice", only gives a quest (user, Dec 23)
      without = { "apprentice" } },
    { keep = true, key = "mail",    label = "Mailbox",            color = { 0.30, 0.55, 1.00 }, on = true },
    { key = "repair",  label = "Repair",             color = { 0.75, 0.75, 0.80 }, on = false,
      words = { "armorer", "weapon merchant", "blacksmithing supplies" } },
    -- Your professions' trainers and supplies follow what this character has
    -- learned; the "All" pair shows everyone else's too.
    { keep = true, key = "prof",    label = "Your Profession Trainers", color = { 0.55, 0.55, 1.00 }, on = true },
    { key = "profall", label = "All Profession Trainers",  color = { 0.55, 0.55, 1.00 }, on = false },
    { key = "class",   label = "Other Class Trainer",color = { 0.60, 0.60, 0.60 }, on = false },
    { keep = true, key = "bank",    label = "Banker",             color = { 1.00, 1.00, 1.00 }, on = false,
      words = { "banker" } },
    { keep = true, key = "auction", label = "Auctioneer",         color = { 0.90, 0.30, 0.30 }, on = false,
      words = { "auctioneer" } },
    { key = "battle",  label = "Battlemaster",       color = { 0.85, 0.20, 0.20 }, on = false,
      words = { "battlemaster" } },
    -- Forever's transmogrifiers and barbers (user, Dec 6)
    { key = "transmog", label = "Transmogrifier",    color = { 0.72, 0.45, 1.00 }, on = true,
      words = { "transmogrif" } },
    { key = "barber",  label = "Barber",             color = { 0.95, 0.60, 0.75 }, on = true,
      words = { "barber" } },
    -- Where to fish for your Fishing skill (user, Dec 6): built-in spots
    -- for the skill range you're in, and pools you've come across.
    { keep = true, key = "fishing", label = "Fishing Spots",      color = { 0.30, 0.85, 0.95 }, on = true },
    { keep = true, key = "supplies",label = "Your Profession Supplies", color = { 0.45, 0.85, 0.95 }, on = true,
      words = { "supplies", "supplier", "reagent" } },
    { key = "supplyall", label = "All Supplies & Reagents", color = { 0.45, 0.85, 0.95 }, on = false },
}

-- ==========================================
-- THIS CHARACTER (Dec 2026)
-- ==========================================
-- Which NPC types show is kept per character. The ones that depend on your
-- class or professions are on Auto until you tick or untick them yourself:
-- they follow your class (pet, stable, ammo), what you've learned (your
-- profession trainers and supplies, weapon masters), and change by
-- themselves when you learn or drop a profession. The rest (flight masters,
-- mailboxes...) start from your last choice on any character.
-- keep = true (user, Dec 10: "only stack non-essential services"): your
-- character's types (the Auto ones) and the everyday services never go in a
-- pile with other marks, only with their own kind (three auctioneers).
-- These are the "main" NPCs: they stay on their spots and stay bright near
-- your arrow (Dec 27; General Goods joined them then).
local AUTO_KEYS = { mytrainer = true, classpet = true, stable = true, ammo = true,
                    weapons = true, prof = true, supplies = true, fishing = true }
local STABLE_CLASSES = { HUNTER = true }
local AMMO_CLASSES = { HUNTER = true, WARRIOR = true, ROGUE = true }

-- Words in a trainer's or vendor's title for each profession (AetherHub's keys).
local PROF_WORDS = {
    alchemy = { "alchem" }, blacksmithing = { "blacksmith", "armorsmith", "weaponsmith" },
    enchanting = { "enchant" }, engineering = { "engineer" }, leatherworking = { "leatherwork" },
    tailoring = { "tailor" }, herbalism = { "herbalis" }, mining = { "mining", "miner" },
    skinning = { "skinn" }, cooking = { "cook", "chef" }, firstaid = { "first aid" },
    fishing = { "fishing", "fisherman" },
}

-- Weapon skills each class can learn in WoW Forever (RankedBoost's weapon
-- table, Nov 12; checked against Warcraft Tavern's trainer list).
local CLASS_WEAPONS = {
    WARRIOR = { "daggers", "swords", "2hswords", "maces", "2hmaces", "axes", "2haxes", "polearms",
                "staves", "fist", "bows", "guns", "crossbows", "thrown" },
    PALADIN = { "swords", "2hswords", "maces", "2hmaces", "axes", "2haxes", "polearms" },
    HUNTER  = { "daggers", "swords", "2hswords", "axes", "2haxes", "polearms", "staves", "fist",
                "bows", "guns", "crossbows", "thrown" },
    ROGUE   = { "daggers", "swords", "maces", "axes", "fist", "bows", "guns", "crossbows", "thrown" },
    PRIEST  = { "daggers", "maces", "staves" },
    SHAMAN  = { "daggers", "maces", "2hmaces", "axes", "2haxes", "staves", "fist" },
    MAGE    = { "daggers", "swords", "staves" },
    WARLOCK = { "daggers", "swords", "staves" },
    DRUID   = { "daggers", "maces", "2hmaces", "staves", "fist" },
}
-- What each Weapon Master teaches, by NPC id.
local WEAPON_MASTERS = {
    [11867] = { "swords", "2hswords", "polearms", "staves", "crossbows", "daggers" },          -- Woo Ping, Stormwind
    [11865] = { "maces", "axes", "2hmaces", "2haxes", "fist", "guns" },                       -- Buliwyf Stonehand, Ironforge
    [13084] = { "daggers", "crossbows", "thrown" },                                           -- Bixi Wobblebonk, Ironforge
    [11866] = { "daggers", "fist", "staves", "bows", "thrown" },                              -- Ilyenia Moonfire, Darnassus
    [11870] = { "daggers", "swords", "2hswords", "polearms", "crossbows" },                   -- Archibald, Undercity
    [11868] = { "daggers", "fist", "staves", "bows", "thrown", "axes", "2haxes" },            -- Sayoc, Orgrimmar
    [2704]  = { "axes", "2haxes", "staves", "bows", "thrown" },                               -- Hanashi, Orgrimmar
    [11869] = { "maces", "2hmaces", "staves", "guns" },                                       -- Ansekhwa, Thunder Bluff
}
-- Skill names in your skills list (Classic's and Forever's spellings).
local WEAPON_SKILL = {
    ["daggers"] = "daggers", ["swords"] = "swords", ["one-handed swords"] = "swords",
    ["two-handed swords"] = "2hswords", ["maces"] = "maces", ["one-handed maces"] = "maces",
    ["two-handed maces"] = "2hmaces", ["axes"] = "axes", ["one-handed axes"] = "axes",
    ["two-handed axes"] = "2haxes", ["polearms"] = "polearms", ["staves"] = "staves",
    ["fist weapons"] = "fist", ["bows"] = "bows", ["guns"] = "guns", ["crossbows"] = "crossbows",
    ["thrown"] = "thrown",
}

local CATEGORY_BY_KEY = {}
for i, cat in ipairs(CATEGORIES) do
    cat.order = i
    CATEGORY_BY_KEY[cat.key] = cat
end

local function ContainsAny(text, words)
    for _, w in ipairs(words) do
        if text:find(w, 1, true) then return true end
    end
    return false
end

-- Returns the main category key for a subtitle (nil if it isn't a service NPC)
-- and, for class trainers, the class they train ("HUNTER").
-- Class trainers are stored as "classtrainer" / "classpet" with their class;
-- which filter they show under depends on the class chosen in the dropdown.
-- flags: the built-in list's NPC flags (16 = trainer). Bloodhoof's Cook,
-- Fisherman, and Skinner are trainers without the word (found Dec 29: 56 of
-- the 270 or so built-in profession trainers never showed as trainers).
local function Classify(subtitle, flags)
    if not subtitle or subtitle == "" then return nil end
    local s = subtitle:lower()

    for _, c in ipairs(CLASS_LIST) do
        if s:find(c.word .. " trainer", 1, true) then return "classtrainer", c.token end
    end
    for token, pet in pairs(CLASS_PET) do
        if s:find(pet.word, 1, true) then return "classpet", token end
    end

    local isTrainer = s:find("trainer", 1, true)
        or s:find("^apprentice") or s:find("^journeyman") or s:find("^expert") or s:find("^artisan")
        or (flags or 0) % 32 >= 16
    if isTrainer and ContainsAny(s, PROFESSIONS) then return "prof" end

    for _, cat in ipairs(CATEGORIES) do
        if cat.words and ContainsAny(s, cat.words) and not (cat.without and ContainsAny(s, cat.without)) then return cat.key end
    end
    return nil
end

-- ==========================================
-- SAVED DATA
-- ==========================================
-- WoW Forever 1.60 has been reported to save account-wide variables without
-- reading them back, so everything is kept in both an account-wide and a
-- per-character table, and the two are merged when the addon loads.

local db
local pinsDirty = true   -- the map pins need redrawing
local LayoutFishZones    -- the zone's fishing level on zone maps (with the pins)

local OPTION_DEFAULTS = {
    useSeed      = true,    -- show the built-in NPC locations (from QuestieDB)
    otherFaction = false,   -- also show NPCs that are only friendly to the other faction
    trainerClass = "AUTO",  -- class for the class trainer filters; "AUTO" = your character's class
    minimap      = true,    -- also show the markers on the minimap
    nodeSkill    = true,    -- herbs and veins say what skill they need (AetherPathfinder_Find.lua)
    trainerGlow  = true,    -- your class and profession trainers glow (AetherLedger says who has something new)
    arrow        = true,    -- our own arrow for you above them (AetherPathfinder_Arrow.lua)
    arrowLap     = 1.3,     -- seconds the lightning takes around it
}

local CLASS_BY_TOKEN = {}
for _, c in ipairs(CLASS_LIST) do CLASS_BY_TOKEN[c.token] = c end

local Mine   -- this character's choices (below)

-- The class the trainer filters follow right now.
local function SelectedClass()
    local mine = Mine and Mine()
    local choice = mine and mine.trainerClass
    if not choice or choice == "AUTO" or not CLASS_BY_TOKEN[choice] then
        choice = select(2, UnitClass("player"))
    end
    return choice
end

local function ClassName(token)
    local names = LOCALIZED_CLASS_NAMES_MALE
    return (names and names[token]) or (token:sub(1, 1) .. token:sub(2):lower())
end

local function HasClassPet()
    return CLASS_PET[SelectedClass()] ~= nil
end

-- What this character knows, read once and again when its skills change.
local known        -- { profs = { words... }, any = bool, weapons = { key = true }, read = bool }
local function Known()
    if known then return known end
    known = { profs = {}, any = false, weapons = {}, read = false }
    local me = AetherHub_Profile and AetherHub_Profile.Get and AetherHub_Profile.Get()
    for _, prof in ipairs((me and me.professions) or {}) do
        for _, w in ipairs(PROF_WORDS[prof.key] or {}) do known.profs[#known.profs + 1] = w end
        known.any = true
        if prof.key == "fishing" then known.fishing = prof.rank or 0 end
    end
    if GetNumSkillLines and GetSkillLineInfo then
        pcall(function()
            for i = 1, GetNumSkillLines() or 0 do
                local name, isHeader = GetSkillLineInfo(i)
                if not isHeader and type(name) == "string" then
                    local key = WEAPON_SKILL[name:lower()]
                    if key then known.weapons[key] = true; known.read = true end
                end
            end
        end)
    end
    return known
end
local function ForgetKnown() known = nil end

local function IsMine(sub)
    local s = sub and sub:lower()
    if not s then return false end
    for _, w in ipairs(Known().profs) do if s:find(w, 1, true) then return true end end
    return false
end

-- True when this Weapon Master teaches a weapon your class can use that you
-- haven't learned. One we don't have a list for counts.
local function TeachesYou(npc)
    local teaches = npc and npc.id and WEAPON_MASTERS[npc.id]
    if not teaches then return true end
    local can = {}
    for _, w in ipairs(CLASS_WEAPONS[select(2, UnitClass("player")) or ""] or {}) do can[w] = true end
    local k = Known()
    for _, w in ipairs(teaches) do
        if can[w] and not k.weapons[w] then return true end
    end
    return false
end

-- Whether an NPC type fits this character's class at all (the others are
-- left out of the lists unless you ask to see every type).
local function Fits(key)
    local class = SelectedClass()
    if key == "stable" then return STABLE_CLASSES[class] == true end
    if key == "ammo" then return AMMO_CLASSES[class] == true end
    if key == "classpet" then return CLASS_PET[class] ~= nil end
    return true
end

-- What Auto means for each type on this character.
local function AutoOn(key)
    if key == "mytrainer" or key == "weapons" then return true end
    if key == "classpet" or key == "stable" or key == "ammo" then return Fits(key) end
    if key == "prof" or key == "supplies" then return Known().any end
    if key == "fishing" then return Known().fishing ~= nil end
    local cat = CATEGORY_BY_KEY and CATEGORY_BY_KEY[key]
    if db and db.filters and db.filters[key] ~= nil then return db.filters[key] and true or false end
    return cat and cat.on or false
end

local function LabelFor(cat)
    if cat.key == "mytrainer" then return ClassName(SelectedClass()) .. " Trainer" end
    if cat.key == "classpet" then
        local pet = CLASS_PET[SelectedClass()]
        return pet and pet.label or "Class Pet Trainer (n/a)"
    end
    return cat.label
end

-- Before the class dropdown, hunters had fixed "hunter" / "pet" filters and
-- learned NPCs were filed under "hunter", "pet" or "class".
local function MigrateClassFilters(merged)
    local f = merged.filters
    if f.hunter ~= nil and f.mytrainer == nil then f.mytrainer = f.hunter end
    if f.pet ~= nil and f.classpet == nil then f.classpet = f.pet end
    f.hunter, f.pet = nil, nil
    for _, list in pairs(merged.npcs) do
        for _, npc in pairs(list) do
            local cats = npc.cats
            if cats and (cats.hunter or cats.pet or cats.class) then
                local hadHunter, hadPet = cats.hunter, cats.pet
                cats.hunter, cats.pet, cats.class = nil, nil, nil
                local cat, forClass = Classify(npc.sub)
                if cat == "classtrainer" or cat == "classpet" then
                    cats[cat] = true
                    npc.forClass = forClass
                elseif hadHunter then
                    cats.classtrainer, npc.forClass = true, "HUNTER"
                elseif hadPet then
                    cats.classpet, npc.forClass = true, "HUNTER"
                end
            end
        end
    end
    -- Learned as flight masters by their title before 1.21.12: apprentices,
    -- who fly nobody (user, Dec 23: Elu on Sauce's map). One with no other
    -- job goes. (In here: this file is at Lua's 200-local limit.)
    for _, list in pairs(merged.npcs) do
        for id, npc in pairs(list) do
            if npc.cats and npc.cats.flight and type(npc.sub) == "string" and npc.sub:lower():find("apprentice", 1, true) then
                npc.cats.flight = nil
                if not next(npc.cats) then list[id] = nil end
            end
        end
    end
end

local function MergeInto(target, source)
    if type(source) ~= "table" then return end
    for key in pairs(OPTION_DEFAULTS) do
        if target[key] == nil and source[key] ~= nil then target[key] = source[key] end
    end
    if type(source.filters) == "table" then
        target.filters = target.filters or {}
        for k, v in pairs(source.filters) do
            if target.filters[k] == nil then target.filters[k] = v end
        end
    end
    if type(source.mailboxes) == "table" then
        target.mailboxes = target.mailboxes or {}
        for mapID, list in pairs(source.mailboxes) do
            if target.mailboxes[mapID] == nil and type(list) == "table" then target.mailboxes[mapID] = list end
        end
    end
    if type(source.fishSpots) == "table" then          -- pools any character has seen
        target.fishSpots = target.fishSpots or {}
        for mapID, list in pairs(source.fishSpots) do
            if type(list) == "table" then
                local into = target.fishSpots[mapID] or {}
                target.fishSpots[mapID] = into
                for _, spot in ipairs(list) do
                    local dup = false
                    for _, have in ipairs(into) do
                        if have[1] == spot[1] and have[2] == spot[2] then dup = true end
                    end
                    if not dup then into[#into + 1] = spot end
                end
            end
        end
    end
    if type(source.knownFlights) == "table" then
        target.knownFlights = target.knownFlights or {}
        for who, list in pairs(source.knownFlights) do
            if type(list) == "table" then
                target.knownFlights[who] = target.knownFlights[who] or {}
                for id, v in pairs(list) do
                    if target.knownFlights[who][id] == nil then target.knownFlights[who][id] = v end
                end
            end
        end
    end
    if type(source.npcs) == "table" then
        target.npcs = target.npcs or {}
        for mapID, list in pairs(source.npcs) do
            target.npcs[mapID] = target.npcs[mapID] or {}
            for id, npc in pairs(list) do
                local mine = target.npcs[mapID][id]
                if not mine or (npc.exact and not mine.exact) then
                    target.npcs[mapID][id] = npc
                end
            end
        end
    end
end

-- This character's choices, keyed by its GUID (available once you're in the
-- world). Made the first time: the types that don't follow your class start
-- from your last choice on any character; a hunter keeps the class choices
-- it had (before this, every character shared the hunter's).
local function MyChoices()
    if not db then return nil end
    local guid = UnitGUID and UnitGUID("player")
    if type(guid) ~= "string" or guid == "" then return nil end
    db.mine = type(db.mine) == "table" and db.mine or {}
    local mine = db.mine[guid]
    if type(mine) ~= "table" then
        mine = {}
        db.mine[guid] = mine
        for _, cat in ipairs(CATEGORIES) do
            if not AUTO_KEYS[cat.key] and db.filters[cat.key] ~= nil then mine[cat.key] = db.filters[cat.key] and true or false end
        end
        -- an existing hunter (it has discovered flight paths) keeps its choices
        if select(2, UnitClass("player")) == "HUNTER" and type(db.knownFlights) == "table" and db.knownFlights[guid] then
            for _, k in ipairs({ "mytrainer", "classpet", "stable", "ammo" }) do
                if db.filters[k] ~= nil and (db.filters[k] and true or false) ~= AutoOn(k) then mine[k] = db.filters[k] and true or false end
            end
            -- "Profession Trainer" used to mean every profession's
            if db.filters.prof then mine.profall = true end
            if db.filters.supplies then mine.supplyall = true end
            if db.trainerClass and db.trainerClass ~= "AUTO" then mine.trainerClass = db.trainerClass end
        end
    end
    return mine
end
Mine = MyChoices

-- Whether an NPC type shows on this character's maps.
local function Shown(key)
    if not db then return false end
    if not Fits(key) and not db.allTypes then return false end
    local mine = Mine()
    if mine and mine[key] ~= nil then return mine[key] and true or false end
    return AutoOn(key)
end
local function IsAuto(key)
    local mine = Mine()
    return not (mine and mine[key] ~= nil)
end
local function SetShown(key, value)
    if not db then return end
    value = value and true or false
    local mine = Mine()
    if mine then mine[key] = value end
    if not AUTO_KEYS[key] then db.filters[key] = value end   -- where a new character starts
    pinsDirty = true
end
local function SetAuto(key)
    local mine = Mine()
    if mine then mine[key] = nil end
    pinsDirty = true
end

-- When you learn or drop a profession, AetherHub's one chat line says what
-- changed on your map (only when your profession trainers or supplies are
-- on Auto).
if AetherHub_Profile and AetherHub_Profile.OnChange then
    AetherHub_Profile.OnChange(function(kind, prof)
        ForgetKnown()
        pinsDirty = true
        if not db then return nil end
        local t, s = IsAuto("prof"), IsAuto("supplies")
        if not (t or s) then return nil end
        local what = (t and s) and "its trainers and supply vendors" or (t and "its trainers" or "its supply vendors")
        return what .. (kind == "learned" and " are on your map" or " are off your map")
    end)
end

local function LoadData()
    local merged = { filters = {}, npcs = {} }
    MergeInto(merged, AetherPathfinderCharDB)
    MergeInto(merged, AetherPathfinderDB)
    -- Each character's NPC type choices, and "every type" (until 1.21.13 they
    -- were saved but not read back, so MyChoices made them again from the
    -- shared filters at every login; user, Dec 23 18:13: Hunter Trainer
    -- unticked itself). The account's table wins: it's the newest.
    local char, account = AetherPathfinderCharDB, AetherPathfinderDB
    merged.mine = {}
    for _, src in ipairs({ type(char) == "table" and char or {}, type(account) == "table" and account or {} }) do
        for guid, choices in pairs(type(src.mine) == "table" and src.mine or {}) do
            if type(choices) == "table" then merged.mine[guid] = choices end
        end
    end
    merged.allTypes = (type(account) == "table" and account or type(char) == "table" and char or {}).allTypes
    MigrateClassFilters(merged)
    for _, cat in ipairs(CATEGORIES) do
        if merged.filters[cat.key] == nil then merged.filters[cat.key] = cat.on end
    end
    for key, value in pairs(OPTION_DEFAULTS) do
        if merged[key] == nil then merged[key] = value end
    end
    -- Drop "pools" learned from our own map pins (Dec 13): names the game
    -- never uses, saved where the player stood, often on dry land.
    if type(merged.fishSpots) == "table" then
        for mapID, list in pairs(merged.fishSpots) do
            if type(list) == "table" then
                for i = #list, 1, -1 do
                    local name = list[i][3]
                    if type(name) == "string" and (name:find(",", 1, true) or name:find("%+%d")) then
                        table.remove(list, i)
                    end
                end
                if #list == 0 then merged.fishSpots[mapID] = nil end
            end
        end
    end
    db = merged
    -- Both saved tables point at the same data from now on.
    AetherPathfinderDB = db
    AetherPathfinderCharDB = db
end

-- ==========================================
-- READING NPCs
-- ==========================================

local function IsSecret(v)
    return issecretvalue ~= nil and issecretvalue(v)
end

local function Readable(v)
    return v ~= nil and not IsSecret(v)
end

-- Hidden tooltip, used when C_TooltipInfo isn't available.
local scanTip = CreateFrame("GameTooltip", "AetherPathfinderScanTip", nil, "GameTooltipTemplate")

local function CleanSubtitle(text)
    if not Readable(text) then return nil end
    text = text:gsub("^<", ""):gsub(">$", "")
    -- The second line is the level line when an NPC has no subtitle.
    if text:find("^" .. (LEVEL or "Level")) then return nil end
    return text
end

local function GetSubtitle(unit)
    if C_TooltipInfo and C_TooltipInfo.GetUnit then
        local ok, data = pcall(C_TooltipInfo.GetUnit, unit)
        if ok and data and data.lines and data.lines[2] then
            local text = CleanSubtitle(data.lines[2].leftText)
            if text then return text end
        end
    end
    local ok = pcall(function()
        scanTip:SetOwner(WorldFrame, "ANCHOR_NONE")
        scanTip:SetUnit(unit)
    end)
    if not ok then return nil end
    local line = _G["AetherPathfinderScanTipTextLeft2"]
    local text = line and CleanSubtitle(line:GetText())
    scanTip:Hide()
    return text
end

-- NPC id from the unit's GUID ("Creature-0-...-<id>-..."), or nil for players/pets.
local function GetNpcID(unit)
    local guid = UnitGUID(unit)
    if not Readable(guid) then return nil end
    local kind, _, _, _, _, id = strsplit("-", guid)
    if kind ~= "Creature" then return nil end
    return tonumber(id)
end

local function GetPlayerSpot()
    local mapID = C_Map.GetBestMapForUnit("player")
    if not mapID then return nil end
    local pos = C_Map.GetPlayerMapPosition(mapID, "player")
    if not pos then return nil end          -- no position inside dungeons
    local x, y = pos:GetXY()
    if not x or (x == 0 and y == 0) then return nil end
    return mapID, x, y
end

-- ==========================================
-- AETHER LOOK
-- ==========================================
-- Navy buttons with a blue edge, so Aether windows are easy to tell apart from
-- Blizzard's. Plain colored textures only: nothing to load, nothing running.
local function AetherFill(button, r, g, b, a)
    local t = button:CreateTexture(nil, "BACKGROUND")
    t:SetColorTexture(r, g, b, a)
    t:SetPoint("TOPLEFT", 1, -1)
    t:SetPoint("BOTTOMRIGHT", -1, 1)
    return t
end

-- A button (use SetText/SetSize/SetScript as usual). small: smaller text.
local function AetherButton(parent, name, small)
    local b = CreateFrame("Button", name, parent, "BackdropTemplate")
    b:SetSize(100, 22)
    if b.SetBackdrop then
        b:SetBackdrop({ edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        b:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    b:SetNormalTexture(AetherFill(b, 0.07, 0.17, 0.32, 0.95))
    b:SetPushedTexture(AetherFill(b, 0.03, 0.09, 0.19, 0.95))
    b:SetDisabledTexture(AetherFill(b, 0.13, 0.13, 0.15, 0.9))
    local hl = AetherFill(b, 0.3, 0.65, 1, 0.3)
    hl:SetBlendMode("ADD")
    b:SetHighlightTexture(hl)
    -- button text in Aether gold, in every window (user, Dec 15 16:59)
    b:SetNormalFontObject(small and "AetherFontNormalSmall" or "AetherFontNormal")
    b:SetHighlightFontObject(small and "AetherFontNormalSmall" or "AetherFontNormal")
    b:SetDisabledFontObject(small and "AetherFontDisableSmall" or "AetherFontDisable")
    b:SetText(" ")
    -- soft rounded corners (AetherHub, Release C)
    b.aetherButton = true
    if AetherHub_Round then AetherHub_Round(b, 5) end
    return b
end


-- ==========================================
-- DISCOVERED FLIGHT PATHS
-- ==========================================
-- Flight masters whose flight path this character hasn't discovered get a red
-- ring and blink. Discovery is learned by talking to a flight master and, more
-- completely, whenever a flight map is open (it lists every known path).

-- Kept per character by the character's GUID (Dec 4): name + realm split
-- one character in two, because Forever's realm name isn't always the same
-- (the user's Jay had "Jay-CAMWOW US2 Realm 7 PvE" and "Jay-"); a flight map
-- corrected one list while directions read the other. Old name lists of
-- this character are merged once: a flight point counts only if every old
-- list has it (a wrong mark in one stays out; one that's really discovered
-- comes back the next time a flight map opens on its continent or you talk
-- to its flight master).
local function OldKeys(name)
    local keys = {}
    for who in pairs(db.knownFlights) do
        if type(who) == "string" and who:sub(1, #name + 1) == name .. "-" and type(db.knownFlights[who]) == "table" then
            keys[#keys + 1] = who
        end
    end
    return keys
end
local function KnownFlights()
    if not db then return {} end
    db.knownFlights = db.knownFlights or {}
    local guid = UnitGUID and UnitGUID("player")
    local name = UnitName("player") or "?"
    if type(guid) ~= "string" or guid == "" then        -- too early in loading: read the old list, save nothing new
        local who = name .. "-" .. ((GetRealmName and GetRealmName()) or "?")
        return db.knownFlights[who] or {}
    end
    local list = db.knownFlights[guid]
    if not list then
        list = {}
        local old, full = OldKeys(name), {}
        for _, who in ipairs(old) do if next(db.knownFlights[who]) then full[#full + 1] = who end end
        if #full > 0 then
            for id, v in pairs(db.knownFlights[full[1]]) do
                local all = v == true
                for i = 2, #full do all = all and db.knownFlights[full[i]][id] == true end
                if all then list[id] = true end
            end
            if #full > 1 then
                print("|cff4da6ffAetherPathfinder:|r your discovered flight points were tidied up. Open a flight map once on each continent to refresh them.")
            end
        end
        for _, who in ipairs(old) do db.knownFlights[who] = nil end
        db.knownFlights[guid] = list
    end
    return list
end

local function MarkFlightKnown(id)
    if id then KnownFlights()[id] = true; pinsDirty = true end
end

-- True for a flight master of a faction you can use whose path you haven't discovered.
local function NeedsDiscovery(npc)
    if not db or not Shown("flight") or not (npc.cats and npc.cats.flight) then return false end
    local group = UnitFactionGroup("player")
    local mine = (group == "Alliance" and 1) or (group == "Horde" and 2) or 3
    if npc.faction and npc.faction ~= 3 and npc.faction ~= mine then return false end
    return not (npc.id and KnownFlights()[npc.id])
end

local function SetClassChoice(choice)
    local mine = Mine()
    if not mine then return end
    choice = (choice and CLASS_BY_TOKEN[choice]) and choice or nil
    mine.trainerClass = choice      -- nil = Auto, your character's class
    pinsDirty = true
end
local function ClassChoice()
    local mine = Mine()
    return (mine and mine.trainerClass) or "AUTO"
end

-- Saves an NPC. exact = true when you are talking to it (you're standing next to it).
-- extraCat adds a category that comes from the window it opened (e.g. "repair").
local function RecordNPC(unit, exact, extraCat, fallbackCat, rough)
    if not db or InCombatLockdown() then return end
    if not UnitExists(unit) or UnitIsPlayer(unit) then return end

    local id = GetNpcID(unit)
    local name = UnitName(unit)
    if not id or not Readable(name) then return end

    local subtitle = GetSubtitle(unit)
    local cat, forClass = Classify(subtitle)
    cat = cat or fallbackCat
    if not cat and not extraCat then return end

    local mapID, x, y = GetPlayerSpot()
    if not mapID then return end

    db.npcs[mapID] = db.npcs[mapID] or {}
    local npc = db.npcs[mapID][id]
    if not npc then
        npc = { id = id, name = name, sub = subtitle, cats = {} }
        db.npcs[mapID][id] = npc
    end
    npc.name = name
    npc.sub = subtitle or npc.sub
    -- whose side it's on: 1 Alliance, 2 Horde, 3 both (neutral)
    local group = UnitFactionGroup and UnitFactionGroup(unit)
    if Readable(group) then
        npc.faction = (group == "Alliance" and 1) or (group == "Horde" and 2) or 3
    end
    if cat then npc.cats[cat] = true end
    if extraCat then npc.cats[extraCat] = true end
    if forClass then npc.forClass = forClass end

    -- A spot from talking to the NPC beats one from hovering over it, and a
    -- close hover beats a rough one from farther away.
    if exact then
        npc.x, npc.y, npc.exact, npc.rough = x, y, true, nil
    elseif not npc.exact and (not rough or npc.rough or not npc.x) then
        npc.x, npc.y = x, y
        npc.rough = rough or nil
    end
    pinsDirty = true
end

-- ==========================================
-- EVENTS
-- ==========================================

-- ==========================================
-- MAILBOXES
-- ==========================================
-- Built-in mailbox spots come from AetherPathfinder_Mail.lua. Opening a mailbox
-- that isn't on the map yet adds it at your spot.

local MAILBOX_SAME_YARDS = 20

local function YardsApart(mapID, x1, y1, x2, y2)
    if C_Map.GetWorldPosFromMapPos and CreateVector2D then
        local ok1, _, a = pcall(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(x1, y1))
        local ok2, _, b = pcall(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(x2, y2))
        if ok1 and ok2 and a and b and not IsSecret(a.x) then
            return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2)
        end
    end
    return math.sqrt((x1 - x2) ^ 2 + (y1 - y2) ^ 2) * 1000   -- rough: a zone is about 1000 yards
end

local function LearnMailbox()
    if not db then return end
    local mapID, x, y = GetPlayerSpot()
    if not mapID then return end
    for _, entry in ipairs((AetherPathfinder_Mailboxes or {})[mapID] or {}) do
        if YardsApart(mapID, x, y, entry[3], entry[4]) < MAILBOX_SAME_YARDS then return end
    end
    db.mailboxes = db.mailboxes or {}
    local list = db.mailboxes[mapID] or {}
    for _, spot in ipairs(list) do
        if YardsApart(mapID, x, y, spot[1], spot[2]) < MAILBOX_SAME_YARDS then return end
    end
    list[#list + 1] = { x, y }
    db.mailboxes[mapID] = list
    pinsDirty = true
end

local SetupMap         -- defined with the map pins below
local SyncFlightPaths  -- defined with the map pins below

local events = CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("UPDATE_MOUSEOVER_UNIT")
events:RegisterEvent("GOSSIP_SHOW")
events:RegisterEvent("MERCHANT_SHOW")
events:RegisterEvent("TRAINER_SHOW")
events:RegisterEvent("PET_STABLE_SHOW")
events:RegisterEvent("TAXIMAP_OPENED")
events:RegisterEvent("BANKFRAME_OPENED")
events:RegisterEvent("AUCTION_HOUSE_SHOW")
events:RegisterEvent("MAIL_SHOW")
pcall(events.RegisterEvent, events, "SKILL_LINES_CHANGED")   -- a profession or weapon learned or dropped

events:SetScript("OnEvent", function(self, event, arg1)
    if event == "ADDON_LOADED" then
        if arg1 == ADDON_NAME then
            LoadData()
            SetupMap()            -- in case the world map is already loaded
        elseif arg1 == "Blizzard_WorldMap" then
            SetupMap()            -- WoW loads the world map the first time it's needed
        end
        return
    elseif event == "PLAYER_LOGIN" then
        SetupMap()
        return
    elseif event == "SKILL_LINES_CHANGED" then
        ForgetKnown()
        pinsDirty = true
        return
    end

    if event == "UPDATE_MOUSEOVER_UNIT" then
        -- Only friendly NPCs close enough that your own spot is a good guess for theirs.
        -- Never in combat: WoW blocks addons from checking distance then, and the
        -- blocked call shows "Interface action failed because of an AddOn".
        if InCombatLockdown() then return end
        if UnitExists("mouseover") and not UnitCanAttack("player", "mouseover") then
            local ok, close = pcall(CheckInteractDistance, "mouseover", 2)       -- about 11 yards
            if ok and close then RecordNPC("mouseover", false)
            else
                -- Farther, up to about 28 yards: still learned (a rough spot,
                -- replaced as soon as you hover it closer or talk to it), so
                -- NPCs you only see from across the road show up too.
                local ok2, near = pcall(CheckInteractDistance, "mouseover", 4)
                if ok2 and near then RecordNPC("mouseover", false, nil, nil, true) end
            end
        end
    elseif event == "MERCHANT_SHOW" then
        local canRepair = CanMerchantRepair and CanMerchantRepair()
        RecordNPC("npc", true, canRepair and "repair" or nil)
    elseif event == "PET_STABLE_SHOW" then
        RecordNPC("npc", true, nil, "stable")
    elseif event == "TAXIMAP_OPENED" then
        RecordNPC("npc", true, nil, "flight")
        SyncFlightPaths(GetNpcID("npc"), UnitGUID("npc"))
    elseif event == "BANKFRAME_OPENED" then
        RecordNPC("npc", true, nil, "bank")
    elseif event == "AUCTION_HOUSE_SHOW" then
        RecordNPC("npc", true, nil, "auction")
    elseif event == "MAIL_SHOW" then
        LearnMailbox()
    else -- GOSSIP_SHOW, TRAINER_SHOW
        RecordNPC("npc", true)
    end
end)

-- ==========================================
-- MAP PINS
-- ==========================================

-- Filled in by SetupMap() once WoW has loaded the world map, which it only does
-- the first time it's needed (often after this addon has loaded).
local mapFrame, scroll, canvas

local pins, usedPins = {}, 0
local rebuildIn = 0     -- seconds until the minimap re-collects nearby NPCs
local PIN_SIZE   = 13.2  -- room for an icon (the dots were 8.4)
local PIN_BORDER = 1.4
local CIRCLE_MASK = "Interface\\CharacterFrame\\TempPortraitAlphaMask"

-- Stored category -> the filter it shows under for the chosen class.
local function ResolveKey(npc, key)
    if key == "classtrainer" then
        return npc.forClass == SelectedClass() and "mytrainer" or "class"
    elseif key == "classpet" then
        return npc.forClass == SelectedClass() and "classpet" or "class"
    elseif key == "prof" then
        return IsMine(npc.sub) and "prof" or "profall"
    elseif key == "supplies" then
        return IsMine(npc.sub) and "supplies" or "supplyall"
    elseif key == "weapons" then
        return TeachesYou(npc) and "weapons" or nil
    end
    return key
end

-- any: whether or not that type is shown on the map (Find an NPC)
local function MainCategory(npc, any)
    local best
    for stored in pairs(npc.cats) do
        local key = ResolveKey(npc, stored)
        local cat = key and CATEGORY_BY_KEY[key]
        if cat and (any or Shown(key)) and (not best or cat.order < best.order) then
            best = cat
        end
    end
    return best
end

local ShowPileTooltip   -- set below (MOVE ASIDE): a pile lists the NPCs in it
local NPCGo = {}        -- DIRECTIONS TO AN NPC, below (the tooltips use it)

-- YOUR TRAINERS glow: professions in royal blue, your class trainer in your
-- class color (NPCGo.Tint, below). (user, Dec 28 13:50: look 2 of
-- mock/npc_interest.py): your class's and your professions', always (Dec 29
-- 07:55: "the glow on all relevant trainers ... class and profession
-- trainers, regardless"). Steady; one with something for you breathes, and
-- its tooltip says what. AetherLedger knows who: new recipes or spells, or a
-- rank you can train. Answers are kept per NPC until its news changes; pins
-- are painted 30 times a second.
function NPCGo.OnMySide(npc)
    local mine = ({ Alliance = 1, Horde = 2 })[UnitFactionGroup("player") or ""]
    return not npc.faction or npc.faction == 3 or npc.faction == mine
end
function NPCGo.IsMyTrainer(npc)
    if not (npc and npc.cats and (npc.cats.classtrainer or npc.cats.prof)) then return false end
    local k = Known()
    if NPCGo.mineBy ~= k then NPCGo.mineBy, NPCGo.mineOf = k, {} end
    local got = NPCGo.mineOf[npc]
    if got == nil then
        local sub = (npc.sub or ""):lower()
        got = NPCGo.OnMySide(npc) and (not sub:find("suppl", 1, true) or sub:find("trainer", 1, true))
            and ((npc.cats.classtrainer and npc.forClass == select(2, UnitClass("player"))) or (npc.cats.prof and IsMine(npc.sub))) and true or false
        NPCGo.mineOf[npc] = got
    end
    return got
end
-- "new": something to learn there. "on": one of yours. false: neither.
function NPCGo.Shine(npc)
    if not (db and db.trainerGlow ~= false) then return false end
    return NPCGo.News(npc) and "new" or NPCGo.IsMyTrainer(npc) and "on" or false
end
function NPCGo.News(npc)
    local T = AetherLedger_Trainers
    if not (npc and npc.cats and (npc.cats.classtrainer or npc.cats.prof) and NPCGo.news and T and T.ForNPC) then return end
    local got = NPCGo.newsOf[npc]
    if got == nil then
        local ok, lines
        if NPCGo.OnMySide(npc) then ok, lines = pcall(T.ForNPC, npc) end
        got = ok and lines or false
        NPCGo.newsOf[npc] = got
    end
    return got or nil
end
-- Once a second: has anything changed?
function NPCGo.CheckNews()
    local T = AetherLedger_Trainers
    local ok, news = false, nil
    if db and db.trainerGlow ~= false and T and T.News then ok, news = pcall(T.News) end
    news = ok and news and #news > 0 and news or nil
    local on, k = db and db.trainerGlow ~= false or false, Known()
    if news ~= NPCGo.news or on ~= NPCGo.wasOn or k ~= NPCGo.wasKnown then
        NPCGo.news, NPCGo.newsOf, NPCGo.wasOn, NPCGo.wasKnown, pinsDirty = news, {}, on, k, true
    end
end
-- Your class trainer's glow is your class color inside a navy edge (user, Dec
-- 31 09:05, "love B": mock/npc_glow_class.py). The edge is what makes Druid,
-- Rogue, and Warrior show on a gold map. Professions keep the royal blue.
NPCGo.TINTS, NPCGo.BLUE = {}, { 0.04, 0.24, 0.85 }
NPCGo.CLASS_A = 0.8                     -- how solid: the color, and its edge
function NPCGo.Tint(npc)                -- the class color, or nil: the blue
    local class = npc and npc.cats and npc.cats.classtrainer and npc.forClass
    if not class then return nil end
    local c = NPCGo.TINTS[class]
    if c == nil then
        local col
        if C_ClassColor and C_ClassColor.GetClassColor then
            local ok, got = pcall(C_ClassColor.GetClassColor, class)
            col = ok and got or nil
        end
        col = col or (RAID_CLASS_COLORS and RAID_CLASS_COLORS[class])
        c = col and col.r and { col.r, col.g, col.b } or false
        NPCGo.TINTS[class] = c
    end
    return c or nil
end
-- tint: a class color (NPCGo.Tint), or nil for the blue
function NPCGo.Glow(pin, on, tint)
    on = not pin.plain and on or false
    if not on then tint = nil end
    if on == (pin.newsGlow or false) and tint == pin.haloTint then return end
    pin.newsGlow = on
    local t = pin.halo
    if not t then
        -- under every icon, its own on top of its neighbors' (user, Dec 29
        -- 07:47: "still no glow": it was there, small, and half covered)
        pin.haloFrame = CreateFrame("Frame", nil, pin)
        pin.haloFrame:SetAllPoints(pin)
        t = pin.haloFrame:CreateTexture(nil, "BACKGROUND", nil, -7)
        t:SetTexture("Interface\\AddOns\\AetherHub\\Media\\wp_glow")
        -- royal blue, his pick (Dec 29 09:53): the light blue was the stack
        -- rings' own color, and faint on bright maps
        t:SetVertexColor(0.04, 0.24, 0.85, NPCGo.HAZE)
        t:SetSize(PIN_SIZE * 3.7, PIN_SIZE * 3.7)
        t:SetPoint("CENTER", pin, "CENTER")
        pin.halo = t
        if t.CreateAnimationGroup then
            local group = t:CreateAnimationGroup()
            group:SetLooping("BOUNCE")
            local fade = group:CreateAnimation("Alpha")
            fade:SetFromAlpha(1); fade:SetToAlpha(0.5); fade:SetDuration(1.6)
            if fade.SetSmoothing then fade:SetSmoothing("IN_OUT") end
            pin.haloAnim, pin.haloFade = group, fade
        end
    end
    if tint ~= pin.haloTint then
        pin.haloTint, pin.haloA = tint, nil         -- NPCGo.Share colors it
        if tint and not pin.haloEdge then
            local e = pin.haloFrame:CreateTexture(nil, "BACKGROUND", nil, -8)
            e:SetTexture("Interface\\AddOns\\AetherHub\\Media\\wp_glow")
            e:SetSize(PIN_SIZE * 4.15, PIN_SIZE * 4.15)
            e:SetPoint("CENTER", pin, "CENTER")
            pin.haloEdge = e
        end
        local size = PIN_SIZE * (tint and 3.1 or 3.7)
        t:SetSize(size, size)
        -- over its dark edge the color can't fade as far, or it goes murky
        if pin.haloFade then pin.haloFade:SetToAlpha(tint and 0.65 or 0.5) end
        NPCGo.Color(pin, tint and NPCGo.CLASS_A or NPCGo.HAZE)
    end
    if pin.haloEdge then pin.haloEdge:SetShown(on and tint and true or false) end
    t:SetShown(on and true or false)
    if pin.haloAnim then if on == "new" then pin.haloAnim:Play() else pin.haloAnim:Stop() end end
end
-- See-through (user, Dec 29 11:42: "the glow is a bit much. can it be
-- transparent?"). Two trainers side by side showed two glows on top of each
-- other, twice as solid: glows that meet share the strength of one.
function NPCGo.Color(pin, a)
    if pin.haloA == a then return end
    pin.haloA = a
    local c = pin.haloTint or NPCGo.BLUE
    pin.halo:SetVertexColor(c[1], c[2], c[3], a)
    if pin.haloTint then pin.haloEdge:SetVertexColor(0.03, 0.05, 0.12, a) end
end
NPCGo.HAZE = 0.45                       -- 1: solid (H, his pick, 12:14)
NPCGo.lit, NPCGo.litX, NPCGo.litY = {}, {}, {}
function NPCGo.Lit(n, pin, x, y)        -- n: how many so far; returns how many now
    if not (pin.newsGlow and pin.halo) then return n end
    n = n + 1
    NPCGo.lit[n], NPCGo.litX[n], NPCGo.litY[n] = pin, x, y
    return n
end
function NPCGo.Share(n)
    local reach = (PIN_SIZE * 2) ^ 2
    local lit, litX, litY = NPCGo.lit, NPCGo.litX, NPCGo.litY
    for i = 1, n do
        local pin, near = lit[i], 1
        for j = 1, n do
            if j ~= i and (litX[i] - litX[j]) ^ 2 + (litY[i] - litY[j]) ^ 2 < reach then near = near + 1 end
        end
        -- one that breathes goes from a bit above the steady strength to a bit below
        local a = pin.haloTint and NPCGo.CLASS_A
            or pin.newsGlow == "new" and math.min(1, NPCGo.HAZE * 4 / 3) or NPCGo.HAZE
        NPCGo.Color(pin, 1 - (1 - a) ^ (1 / near))
    end
end
function NPCGo.Raise(pin)
    if not (pin.newsGlow and pin.haloFrame and pin.mainLevel) then return end
    pin:SetFrameLevel(pin.mainLevel + 1)
    pin.haloFrame:SetFrameLevel(math.max(0, pin.restLevel - 1))
end

local function ShowPinTooltip(pin)
    if pin.members and #pin.members > 1 and ShowPileTooltip then return ShowPileTooltip(pin) end
    local npc = pin.npc
    if not npc then return end
    GameTooltip:SetOwner(pin, pin.tooltipAnchor or "ANCHOR_RIGHT")
    GameTooltip:AddLine(npc.name, 1, 1, 1)
    if npc.sub then GameTooltip:AddLine(npc.sub, 0.8, 0.8, 0.8) end
    -- extra lines a marker brings (fishing spots: the zone's fishing level)
    for _, l in ipairs(npc.lines or {}) do GameTooltip:AddLine(l[1], l[2], l[3], l[4]) end
    local keys, seen = {}, {}
    for stored in pairs(npc.cats) do
        local cat = CATEGORY_BY_KEY[ResolveKey(npc, stored)]
        if cat and not seen[cat] then seen[cat] = true; keys[#keys + 1] = cat end
    end
    table.sort(keys, function(a, b) return a.order < b.order end)
    for _, cat in ipairs(keys) do
        -- Other classes' trainers say which class they train.
        local text = LabelFor(cat)
        if cat.key == "class" and npc.forClass then
            text = ClassName(npc.forClass) .. " (" .. cat.label .. ")"
        end
        local c = cat.text or cat.color
        GameTooltip:AddLine(text, c[1], c[2], c[3])
    end
    GameTooltip:AddLine(string.format("%.1f, %.1f%s", npc.x * 100, npc.y * 100,
        npc.exact and "" or "  (approx.)"), 0.6, 0.6, 0.6)
    if NeedsDiscovery(npc) then
        GameTooltip:AddLine("Flight path not discovered yet", 1, 0.25, 0.25)
    end
    for _, line in ipairs(NPCGo.News(npc) or {}) do GameTooltip:AddLine(line, 0.3, 0.65, 1) end
    if npc.source then
        GameTooltip:AddLine(npc.source, 0.45, 0.6, 0.75)
    elseif npc.seed then
        GameTooltip:AddLine("Built-in location (QuestieDB)", 0.45, 0.6, 0.75)
    end
    if pin.world then NPCGo.Hint(false, pin) end
    GameTooltip:Show()
end

-- ==========================================
-- DIRECTIONS TO AN NPC (user Dec 16 03:54, A and B of mock/npc_directions.py)
-- ==========================================
-- Click an NPC's icon on the world map (or Directions in Find an NPC) and
-- AetherLedger plans the trip there, boats and flights included; right-click
-- adds an AetherCoords waypoint. Without AetherLedger, a click adds the
-- waypoint. mapID: the map npc.x / npc.y are on.
function NPCGo.CanDirect() return AetherLedger_Travel and AetherLedger_Travel.Start and true or false end
function NPCGo.CanMark() return AetherCoords_API and AetherCoords_API.AddWaypoint and true or false end
function NPCGo.Note(npc) return (npc.name or "?") .. ((npc.sub and npc.sub ~= "") and (" (" .. npc.sub .. ")") or "") end
function NPCGo.Mark(npc, mapID)
    if not (npc and mapID and npc.x and NPCGo.CanMark()) then return false end
    local wp = AetherCoords_API.AddWaypoint(mapID, npc.x, npc.y, NPCGo.Note(npc), npc.name)
    -- a waypoint you placed: directions somewhere else end (user Dec 18 06:38)
    if wp and AetherLedger_Travel and AetherLedger_Travel.WaypointPlaced then pcall(AetherLedger_Travel.WaypointPlaced, wp) end
    return true
end
function NPCGo.Go(npc, mapID)
    if not (npc and mapID and npc.x) then return false end
    if NPCGo.CanDirect() then
        -- a star on the NPC too (user Dec 16 09:23: nothing on the map showed
        -- where Arnold Leland was): Ledger's own, so it goes when you get there
        -- or close the directions. The title is the name, then the job (09:28).
        if AetherLedger_PlaceWaypoint then AetherLedger_PlaceWaypoint(mapID, npc.x, npc.y, NPCGo.Note(npc), npc.name) end
        local sub = (npc.sub and npc.sub ~= "") and npc.sub or nil
        AetherLedger_Travel.Start({ name = npc.name or "?", sub = sub, map = mapID, x = npc.x, y = npc.y })
        return true
    end
    if NPCGo.Mark(npc, mapID) then
        print("|cff4da6ffAetherPathfinder:|r waypoint added at " .. (npc.name or "?") .. " (directions need AetherLedger).")
        return true
    end
    return false
end
-- The waypoints sitting on this icon's NPCs. Their star is under the icon, so
-- the icon gets the clicks: a right-click there takes the waypoint off, and
-- directions leading to it end (user, Dec 29 07:49: "right clicking the
-- waypoint on the world map to end trip does nothing": it added another one).
function NPCGo.StarsOn(pin)
    local out = {}
    local mapID = mapFrame and mapFrame.GetMapID and mapFrame:GetMapID()
    local api = AetherCoords_API
    if not (mapID and api and api.List and api.Remove) then return out end
    local who = pin.members and #pin.members > 0 and pin.members or { { npc = pin.npc } }
    for _, wp in ipairs(api.List()) do
        for _, it in ipairs(who) do
            local npc = it.npc
            if npc and npc.x and wp.map == mapID and math.abs((wp.x or -1) - npc.x) < 0.002 and math.abs((wp.y or -1) - npc.y) < 0.002 then
                out[#out + 1] = wp
                break
            end
        end
    end
    return out
end
function NPCGo.TakeStars(pin)
    local stars = NPCGo.StarsOn(pin)
    for i, wp in ipairs(stars) do
        AetherCoords_API.Remove(wp, i > 1)
        if AetherLedger_Travel and AetherLedger_Travel.WaypointRemoved then pcall(AetherLedger_Travel.WaypointRemoved, wp) end
    end
    return #stars > 0
end
-- the tooltip's last lines on a world map icon
function NPCGo.Hint(pile, pin)
    if not (NPCGo.CanDirect() or NPCGo.CanMark()) then return end
    local star = pin and #NPCGo.StarsOn(pin) > 0
    if pile then
        GameTooltip:AddLine(NPCGo.CanDirect() and "Click: pick who to go to" or "Click: pick a waypoint", 0.47, 0.86, 0.47)
        if star then GameTooltip:AddLine("Right-click: remove the waypoint", 0.47, 0.75, 1) end
        return
    end
    if NPCGo.CanDirect() then GameTooltip:AddLine("Click: directions here", 0.47, 0.86, 0.47) end
    if star then GameTooltip:AddLine("Right-click: remove the waypoint", 0.47, 0.75, 1)
    elseif NPCGo.CanMark() then GameTooltip:AddLine((NPCGo.CanDirect() and "Right-click" or "Click") .. ": add a waypoint", 0.47, 0.75, 1) end
end

-- A click on a world map icon. One NPC: directions (left) or a waypoint
-- (right). A pile: a list of who's in it, to pick from.
function NPCGo.PinClick(pin, button)
    local mapID = mapFrame and mapFrame.GetMapID and mapFrame:GetMapID()
    if not mapID then return end
    if button == "RightButton" and NPCGo.TakeStars(pin) then GameTooltip:Hide(); return end
    local waypoint = (button == "RightButton") or not NPCGo.CanDirect()
    local act = waypoint and NPCGo.Mark or NPCGo.Go
    local list = pin.members
    if list and #list > 1 then
        if not (MenuUtil and MenuUtil.CreateContextMenu) then return end
        GameTooltip:Hide()
        MenuUtil.CreateContextMenu(pin, function(_, root)
            root:CreateTitle(waypoint and "Add a waypoint at..." or "Directions to...")
            for _, it in ipairs(list) do
                local npc = it.npc
                local label = (npc.name or "?") .. ((npc.sub and npc.sub ~= "") and ("  |cff999999" .. npc.sub .. "|r") or "")
                root:CreateButton(label, function() act(npc, mapID) end)
            end
        end)
        return
    end
    if pin.npc then
        GameTooltip:Hide()
        act(pin.npc, mapID)
    end
end

-- Makes a texture round by masking it with a circle the same size.
local function Round(owner, tex)
    if not owner.CreateMaskTexture then return end
    local mask = owner:CreateMaskTexture()
    mask:SetTexture(CIRCLE_MASK, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
    mask:SetAllPoints(tex)
    tex:AddMaskTexture(mask)
end

-- A round marker: a black ring around a colored dot, with a soft glow on hover.
local function MakePin(parent)
    local pin = CreateFrame("Button", nil, parent)
    pin.isAetherPin = true
    pin:SetSize(PIN_SIZE, PIN_SIZE)

    pin.border = pin:CreateTexture(nil, "BACKGROUND")
    pin.border:SetAllPoints()
    pin.border:SetColorTexture(0, 0, 0, 0.9)
    Round(pin, pin.border)

    pin.dot = pin:CreateTexture(nil, "ARTWORK")
    pin.dot:SetPoint("TOPLEFT", PIN_BORDER, -PIN_BORDER)
    pin.dot:SetPoint("BOTTOMRIGHT", -PIN_BORDER, PIN_BORDER)
    Round(pin, pin.dot)

    pin.icon = pin:CreateTexture(nil, "ARTWORK", nil, 1)
    pin.icon:SetPoint("TOPLEFT", PIN_BORDER, -PIN_BORDER)
    pin.icon:SetPoint("BOTTOMRIGHT", -PIN_BORDER, PIN_BORDER)
    Round(pin, pin.icon)

    pin.glow = pin:CreateTexture(nil, "HIGHLIGHT")
    pin.glow:SetPoint("TOPLEFT", -PIN_BORDER, PIN_BORDER)
    pin.glow:SetPoint("BOTTOMRIGHT", PIN_BORDER, -PIN_BORDER)
    pin.glow:SetColorTexture(1, 1, 1, 0.35)
    Round(pin, pin.glow)

    pin:SetScript("OnEnter", ShowPinTooltip)
    pin:SetScript("OnLeave", function() GameTooltip:Hide() end)
    return pin
end

-- ==========================================
-- PILES AND LEAD LINES (user, Dec 9 08:33-08:55; see
-- AetherPathfinder_Arrange.lua). Colors: "all blue" (08:55): Aether blue
-- rings and edges, navy fill, white count; the line is navy with a blue
-- edge and ends in a blue dot ringed in black. No gold: gold is the color
-- of the quest markers these lines run next to.
-- ==========================================
local AE_BLUE = { 0.3, 0.65, 1 }
local AE_NAVY = { 0.08, 0.13, 0.31 }
local PILE_STEP = 2            -- how far each ring behind a pile peeks out (up and left)
local BUBBLE = 10.5            -- the count bubble (09:34: 7.6 was too small to read)
local COUNT_FONT = 8.5         -- its number (was 5.6)
local LINE_EDGE, LINE_CORE, LEAD_DOT = 2.2, 0.8, 3.8

local function RoundTex(owner, layer, sub, size, r, g, b, a)
    local t = owner:CreateTexture(nil, layer, nil, sub)
    t:SetSize(size, size)
    t:SetColorTexture(r, g, b, a or 1)
    Round(owner, t)
    return t
end

-- The rings behind a pile and its count bubble, made the first time a pin
-- shows a pile.
local function MakePileParts(pin)
    local parts = { rings = {} }
    for k = 2, 1, -1 do
        local edge = RoundTex(pin, "BACKGROUND", -8 + 2 * (2 - k), PIN_SIZE, AE_BLUE[1], AE_BLUE[2], AE_BLUE[3])
        edge:SetPoint("CENTER", pin, "CENTER", -PILE_STEP * k, PILE_STEP * k)
        local fill = RoundTex(pin, "BACKGROUND", -7 + 2 * (2 - k), PIN_SIZE - 2 * PIN_BORDER, 0.05, 0.07, 0.12)
        fill:SetPoint("CENTER", edge, "CENTER")
        parts.rings[#parts.rings + 1] = edge
        parts.rings[#parts.rings + 1] = fill
    end
    local bubble = CreateFrame("Frame", nil, pin)
    bubble:SetSize(BUBBLE, BUBBLE)
    bubble:SetPoint("CENTER", pin, "CENTER", PIN_SIZE * 0.38, -PIN_SIZE * 0.38)
    bubble:SetFrameLevel(pin:GetFrameLevel() + 2)
    local be = RoundTex(bubble, "ARTWORK", 0, BUBBLE, AE_BLUE[1], AE_BLUE[2], AE_BLUE[3])
    be:SetPoint("CENTER")
    local bf = RoundTex(bubble, "ARTWORK", 1, BUBBLE - 1.6, AE_NAVY[1], AE_NAVY[2], AE_NAVY[3])
    bf:SetPoint("CENTER")
    local fs = bubble:CreateFontString(nil, "OVERLAY")
    fs:SetFont(AetherFontFile("Bold"), COUNT_FONT, "")
    fs:SetTextColor(1, 1, 1)
    fs:SetPoint("CENTER", bubble, "CENTER", 0, 0.2)
    parts.bubble, parts.count = bubble, fs
    pin.pile = parts
    return parts
end

-- Shows a pin as a pile of n NPCs (n >= 2), or as a single icon.
local function SetPile(pin, n)
    local parts = pin.pile
    if n and n > 1 then
        parts = parts or MakePileParts(pin)
        for _, t in ipairs(parts.rings) do t:Show() end
        parts.count:SetText(n > 99 and "99" or tostring(n))
        parts.bubble:SetFrameLevel(pin:GetFrameLevel() + 2)
        parts.bubble:Show()
    elseif parts then
        for _, t in ipairs(parts.rings) do t:Hide() end
        parts.bubble:Hide()
    end
end

-- A lead line from a moved icon back to where the NPC stands. Lives in its
-- own frame just under the icon, on the same parent and scale.
local function GetLead(pin)
    local lead = pin.lead
    if lead then return lead end
    lead = CreateFrame("Frame", nil, pin:GetParent())
    lead:SetSize(1, 1)
    lead:EnableMouse(false)
    if lead.CreateLine then
        lead.edge = lead:CreateLine(nil, "ARTWORK", nil, 0)
        lead.edge:SetColorTexture(AE_BLUE[1], AE_BLUE[2], AE_BLUE[3], 1)
        lead.edge:SetThickness(LINE_EDGE)
        lead.core = lead:CreateLine(nil, "ARTWORK", nil, 1)
        lead.core:SetColorTexture(AE_NAVY[1], AE_NAVY[2], AE_NAVY[3], 1)
        lead.core:SetThickness(LINE_CORE)
    end
    lead.ring = RoundTex(lead, "ARTWORK", 2, LEAD_DOT, 0, 0, 0, 1)
    lead.dot = RoundTex(lead, "ARTWORK", 3, LEAD_DOT - 1.2, AE_BLUE[1], AE_BLUE[2], AE_BLUE[3])
    pin.lead = lead
    return lead
end

local function HideLead(pin)
    if pin.lead then pin.lead:Hide() end
end

-- relTo/point: what x, y are measured from (the minimap's CENTER, the map
-- canvas's TOPLEFT). (x, y) = the icon, (tx, ty) = where the NPC stands.
local QUEST_STOP = 6   -- a line to a quest giver ends this far from the "?" (its edge)
local function ShowLead(pin, relTo, point, x, y, tx, ty, scale, stopAtQuest)
    local lead = GetLead(pin)
    lead:SetScale(scale or 1)
    lead:SetFrameLevel(math.max(0, pin:GetFrameLevel() - 1))
    lead:ClearAllPoints()
    lead:SetPoint("CENTER", relTo, point, tx, ty)
    lead.ring:ClearAllPoints(); lead.ring:SetPoint("CENTER", relTo, point, tx, ty)
    lead.dot:ClearAllPoints();  lead.dot:SetPoint("CENTER", relTo, point, tx, ty)
    lead.ring:SetShown(not stopAtQuest)
    lead.dot:SetShown(not stopAtQuest)
    if lead.edge then
        local dx, dy = tx - x, ty - y
        local d = math.sqrt(dx * dx + dy * dy)
        local from = PIN_SIZE / 2
        local to = stopAtQuest and QUEST_STOP or 0
        if d > from + to + 1 then
            local sx, sy = x + dx / d * from, y + dy / d * from
            local ex, ey = tx - dx / d * to, ty - dy / d * to
            for _, line in ipairs({ lead.edge, lead.core }) do
                line:SetStartPoint(point, relTo, sx, sy)
                line:SetEndPoint(point, relTo, ex, ey)
                line:Show()
            end
        else
            lead.edge:Hide(); lead.core:Hide()
        end
    end
    lead:Show()
end

-- Colors a marker for its category (the ring is black unless the category says otherwise).
-- A slow blink (fade to faint and back) for a texture.
local function MakeBlink(tex)
    if not tex.CreateAnimationGroup then return nil end
    local group = tex:CreateAnimationGroup()
    group:SetLooping("BOUNCE")
    local fade = group:CreateAnimation("Alpha")
    fade:SetFromAlpha(1)
    fade:SetToAlpha(0.15)
    fade:SetDuration(0.5)
    if fade.SetSmoothing then fade:SetSmoothing("IN_OUT") end
    return group
end

local function SetBlinking(pin, on)
    if on == (pin.blinking or false) then return end
    pin.blinking = on
    if on and not pin.blinks then
        pin.blinks = { MakeBlink(pin.border), MakeBlink(pin.dot), MakeBlink(pin.icon) }
    end
    for _, group in pairs(pin.blinks or {}) do
        if on then group:Play() else group:Stop() end
    end
end

-- ==========================================
-- MARKER ICONS
-- ==========================================
-- Icons WoW already ships (the minimap's town tracking icons, class crests,
-- profession and item icons): nothing extra to load. If an icon can't be
-- found, the marker falls back to a plain colored dot.
local TRACKING = "Interface\\Minimap\\Tracking\\"
local ICONS = {
    transmog = { TRACKING .. "Transmogrifier", "Interface\\Icons\\INV_Enchant_ShardShadowfrostLarge", "Interface\\Icons\\INV_Misc_Gem_Variety_02" },
    fishing  = { "Interface\\Icons\\Trade_Fishing", TRACKING .. "Profession" },
    barber   = { TRACKING .. "Barbershop", "Interface\\Icons\\INV_Misc_Comb_02", "Interface\\Icons\\INV_Misc_Comb_01" },
    flight   = { TRACKING .. "FlightMaster" },
    inn      = { TRACKING .. "Innkeeper" },
    bank     = { TRACKING .. "Banker" },
    auction  = { TRACKING .. "Auctioneer" },
    mail     = { TRACKING .. "Mailbox" },
    repair   = { TRACKING .. "Repair" },
    stable   = { TRACKING .. "StableMaster" },
    food     = { TRACKING .. "Food" },
    supplies = { TRACKING .. "Reagents", "Interface\\Icons\\INV_Misc_Dust_02" },
    general  = { "Interface\\Icons\\INV_Misc_Bag_10", TRACKING .. "Banker" },
    ammo     = { "Interface\\Icons\\INV_Ammo_Arrow_02", TRACKING .. "Ammunition" },
    prof     = { TRACKING .. "Profession" },
    profall  = { TRACKING .. "Profession" },
    supplyall = { TRACKING .. "Reagents", "Interface\\Icons\\INV_Misc_Dust_02" },
    weapons  = { "Interface\\Icons\\INV_Sword_04", TRACKING .. "Class" },
    class    = { TRACKING .. "Class" },
    battle   = { TRACKING .. "BattleMaster", "Interface\\Icons\\INV_BannerPVP_02" },
}
-- Profession trainers get their profession's icon (matched in their title).
local PROFESSION_ICONS = {
    { "alchem",      "Interface\\Icons\\Trade_Alchemy" },
    { "blacksmith",  "Interface\\Icons\\Trade_BlackSmithing" },
    { "enchant",     "Interface\\Icons\\Trade_Engraving" },
    { "engineer",    "Interface\\Icons\\Trade_Engineering" },
    { "leatherwork", "Interface\\Icons\\INV_Misc_ArmorKit_17" },
    { "tailor",      "Interface\\Icons\\Trade_Tailoring" },
    { "herbalis",    "Interface\\Icons\\Spell_Nature_NatureTouchGrow" },
    { "mining",      "Interface\\Icons\\Trade_Mining" },
    { "miner",       "Interface\\Icons\\Trade_Mining" },
    { "skinning",    "Interface\\Icons\\INV_Misc_Pelt_Wolf_01" },
    { "cook",        "Interface\\Icons\\INV_Misc_Food_15" },
    { "first aid",   "Interface\\Icons\\Spell_Holy_SealOfSacrifice" },
    { "fishing",     "Interface\\Icons\\Trade_Fishing" },
}
-- Class pet and demon trainers.
local PET_ICONS = {
    HUNTER  = "Interface\\Icons\\Ability_Hunter_BeastTaming",
    WARLOCK = "Interface\\Icons\\Spell_Shadow_SummonImp",
    MAGE    = "Interface\\Icons\\Spell_Arcane_PortalOrgrimmar",
}
-- Mage portal trainers: your own capital's portal (it was Orgrimmar's for
-- everyone; user, Nov 28 faction audit).
local function PetIcon(cls)
    if cls == "MAGE" and UnitFactionGroup and UnitFactionGroup("player") == "Alliance" then
        return "Interface\\Icons\\Spell_Arcane_PortalStormwind"
    end
    return PET_ICONS[cls]
end
local CLASS_CRESTS = "Interface\\TargetingFrame\\UI-Classes-Circles"

local missing = {}   -- icon paths the game didn't have

-- Tries each path; true if one loaded. Interface\Icons squares are trimmed
-- a little so their built-in frame doesn't show in the round marker.
local function TryIcon(tex, paths)
    for _, path in ipairs(paths) do
        if path and not missing[path] then
            local ok = tex:SetTexture(path)
            if ok ~= false then
                if path:find("Interface\\Icons\\", 1, true) then tex:SetTexCoord(0.08, 0.92, 0.08, 0.92)
                else tex:SetTexCoord(0, 1, 0, 1) end
                return true
            end
            missing[path] = true
        end
    end
    return false
end

local function SetIcon(pin, cat, npc)
    local tex, key = pin.icon, cat.key
    -- Class trainers: the class crest.
    if (key == "mytrainer" or key == "class") and npc and npc.forClass and CLASS_ICON_TCOORDS
            and CLASS_ICON_TCOORDS[npc.forClass] and not missing[CLASS_CRESTS] then
        if tex:SetTexture(CLASS_CRESTS) ~= false then
            local c = CLASS_ICON_TCOORDS[npc.forClass]
            tex:SetTexCoord(c[1], c[2], c[3], c[4])
            return true
        end
        missing[CLASS_CRESTS] = true
    end
    if key == "mytrainer" or key == "class" then return TryIcon(tex, ICONS.class) end
    if key == "classpet" then
        return TryIcon(tex, { npc and npc.forClass and PetIcon(npc.forClass), TRACKING .. "StableMaster" })
    end
    if key == "prof" or key == "profall" then
        local sub = npc and npc.sub and npc.sub:lower() or ""
        for _, pair in ipairs(PROFESSION_ICONS) do
            if sub:find(pair[1], 1, true) then return TryIcon(tex, { pair[2], TRACKING .. "Profession" }) end
        end
    end
    return ICONS[key] and TryIcon(tex, ICONS[key]) or false
end

-- Colors a marker for its category: the ring takes the category's color (the
-- flight master's is white) around the icon. Undiscovered flight masters get
-- a red ring and blink. Without an icon it's the old colored dot.
local function Paint(pin, cat, npc)
    local c, r = cat.color, cat.ring
    local alert = npc and NeedsDiscovery(npc)
    -- Only reload the icon when the marker shows a different kind of NPC.
    local iconKey = cat.key .. "|" .. tostring(npc and npc.forClass) .. "|" .. tostring(npc and npc.sub)
    if pin.iconKey ~= iconKey then
        pin.iconKey, pin.hasIcon = iconKey, SetIcon(pin, cat, npc)
    end
    local hasIcon = pin.hasIcon
    pin.icon:SetShown(hasIcon)
    if hasIcon then
        pin.dot:SetColorTexture(0.06, 0.07, 0.1, 1)          -- dark backing behind the icon
        local ring = r or c
        if alert then pin.border:SetColorTexture(1, 0.1, 0.1, 1)
        else pin.border:SetColorTexture(ring[1], ring[2], ring[3], 1) end
    else
        pin.dot:SetColorTexture(c[1], c[2], c[3], 1)
        if alert then pin.border:SetColorTexture(1, 0.1, 0.1, 1)
        elseif r then pin.border:SetColorTexture(r[1], r[2], r[3], 0.9)
        else pin.border:SetColorTexture(0, 0, 0, 0.9) end
    end
    SetBlinking(pin, alert)
    local shine = NPCGo.Shine(npc)
    NPCGo.Glow(pin, shine, shine and NPCGo.Tint(npc))
end

-- Markers under (or right next to) your character's arrow move aside (MOVE
-- ASIDE, below) so the arrow stays easy to spot. Until 1.18 they faded.

local function GetPin(i)
    local pin = pins[i]
    if pin then return pin end
    pin = MakePin(canvas)
    pin.world = true
    pin:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    pin:SetScript("OnClick", function(self, button) NPCGo.PinClick(self, button) end)
    pins[i] = pin
    return pin
end

local lastMapID, lastScale

local function GetCanvasScale()
    if scroll.GetCanvasScale then
        local ok, s = pcall(scroll.GetCanvasScale, scroll)
        if ok and s and s > 0 then return s end
    end
    return 1
end

-- ==========================================
-- BUILT-IN NPC LOCATIONS (AetherPathfinder_Data.lua, from QuestieDB)
-- ==========================================
-- Each entry: { npcID, name, subtitle, npcFlags, faction, x, y }
-- faction: 1 = Alliance, 2 = Horde, 3 = both.

local NPC_FLAG = {
    FLIGHT = 8, INN = 128, BANK = 256, AUCTION = 4096, STABLE = 8192, REPAIR = 16384,
}
local FLAG_CATEGORY = {
    { NPC_FLAG.STABLE, "stable" }, { NPC_FLAG.FLIGHT, "flight" }, { NPC_FLAG.INN, "inn" },
    { NPC_FLAG.BANK, "bank" }, { NPC_FLAG.AUCTION, "auction" }, { NPC_FLAG.REPAIR, "repair" },
}

local seedCache = {}   -- data entry -> pin object (built the first time it's shown)

-- Forever's three transmogrifiers aren't in the built-in data (it comes
-- from Classic's NPCs): name, title, faction (1 Alliance, 2 Horde), x, y.
-- Spots: Warcraft Tavern / ConquestCapped (Dec 2026). Once you've hovered
-- or talked to one, the learned one (with its real id) takes its place.
local EXTRA_NPCS = {
    [1453] = { { "Fyrenz Vishonar", "Transmogrifier", 1, 0.480, 0.845 } },       -- Stormwind, Mage Quarter
    [1454] = { { "Mon'ye", "Transmogrifier", 2, 0.462, 0.535 } },                -- Orgrimmar, Cleft of Shadow
    [1416] = { { "Spellweaver Thaldris", "Transmogrifier", 1, 0.178, 0.605 } },  -- Dalaran, Alterac Mountains
    -- Riverglades: QuestieDB has the zone but nobody in it (user, Dec 23 04:30:
    -- "No NPCs show up on map"). Spots two or more guides agree on (Wowhead,
    -- warcraft.wiki.gg, WoW Handbook, KingBoost, Warcraft Tavern). Powderfuse
    -- Port's flight masters are left out: the guides disagree about them, and
    -- those that list them say they have no routes.
    [2548] = { { "Gretchen Mayberry", "Gryphon Master", 1, 0.606, 0.816 },         -- Farholde Keep
               { "Barracks Master Harlan", "Innkeeper", 1, 0.646, 0.842 },
               { "Wheatley", "Stable Master", 1, 0.635, 0.850 },
               { "Melanie Sable", "Expert Enchanter", 1, 0.662, 0.832 },
               { "Innkeeper Zizplink", "Innkeeper", 3, 0.788, 0.540 },             -- Powderfuse Port
               { "Grakna", "Wind Rider Master", 2, 0.596, 0.450 },                 -- Rog'mar
               { "Innkeeper Toka", "Innkeeper", 2, 0.580, 0.450 } },
    -- Zephras Isle and Shen'dralas: the same gap (user Dec 23 08:21, "both").
    -- Trainers and inns: two or more guides agree within half a point (Wowhead,
    -- wowforeverinfo, Warcraft Tavern, wowforever.be, magicgameworld). Bank,
    -- auction house, and stable: MMONerds, Izoate, ConquestCapped, and the
    -- client's own building signs (warcraftmaps). Vendors' spots: Out of Games,
    -- their towns confirmed by Fextralife. Neither zone has a flight master.
    -- Darkspear Islands is a battleground: nobody to list. A 6th value is the
    -- category, for titles that don't say it. Everyone here serves both sides.
    [2521] = {
        -- Thendal Village (class trainers teach up to level 6)
        { "Xyton Silverwind", "Druid Trainer", 3, 0.417, 0.234 },
        { "Tai'ree Farsight", "Hunter Trainer", 3, 0.425, 0.237 },
        { "Dorii Brightwhisper", "Mage Trainer", 3, 0.416, 0.237 },
        { "Akeri Duskblade", "Rogue Trainer", 3, 0.437, 0.243 },
        { "Windshaper Boro", "Shaman Trainer", 3, 0.428, 0.236 },
        { "Blademaster Ren", "Warrior Trainer", 3, 0.437, 0.242 },
        { "Fevrath Skyhammer", "Armorer & Shieldcrafter", 3, 0.434, 0.234 },
        -- Shen'dar Village
        { "Coriella Calmbreeze", "Innkeeper", 3, 0.431, 0.433 },
        { "Naeluna Swiftmend", "Druid Trainer", 3, 0.452, 0.443 },
        { "Elayaa Easewind", "Hunter Trainer", 3, 0.452, 0.443 },
        { "Shenaan Spellwind", "Mage Trainer", 3, 0.451, 0.459 },
        { "Miriaan Mistblade", "Rogue Trainer", 3, 0.431, 0.433 },
        { "Aarnor Galestrike", "Shaman Trainer", 3, 0.435, 0.449 },
        { "Corsan Earthrazer", "Warrior Trainer", 3, 0.449, 0.452 },
        { "Nyassa Swiftdraught", "Alchemy Trainer", 3, 0.438, 0.436 },
        { "Aedi Thriceforged", "Blacksmithing Trainer", 3, 0.448, 0.444 },
        { "Nasalanna Windsinger", "Enchanting Trainer", 3, 0.432, 0.432 },
        { "Indari Sunseam", "Leatherworking Trainer", 3, 0.446, 0.445 },
        { "Taleen Shimmerthread", "Tailoring Trainer", 3, 0.448, 0.442 },
        { "Halassa Fernbreeze", "Herbalism Trainer", 3, 0.430, 0.436 },
        { "Messana Crestwind", "Mining Trainer", 3, 0.448, 0.445 },
        { "Mendalass Tattermend", "Skinning Trainer", 3, 0.432, 0.435 },
        { "Zerril Softbreeze", "Cooking Trainer", 3, 0.438, 0.438 },
        { "Naleeia Tattermend", "First Aid Trainer", 3, 0.430, 0.462 },
        { "Fenn Fairweather", "Fishing Trainer", 3, 0.450, 0.484 },
        -- Valanaar
        { "Donaal Downbreeze", "Innkeeper", 3, 0.622, 0.728 },
        { "Baelann Favorbreeze", "Banker", 3, 0.580, 0.769 },
        { "Zelena Favorbreeze", "Auctioneer", 3, 0.578, 0.770 },
        { "Genn Fairweather", "Stable Master", 3, 0.538, 0.812 },
        { "Antelariaa Cloudgaze", "General Goods", 3, 0.630, 0.778 },
        { "Iallion Featherfall", "Trade Supplies", 3, 0.590, 0.756 },
        { "Elaria Anvilwind", "Artisan Armorsmith", 3, 0.595, 0.761, "repair" },
        { "Lotheluum Starbreeze", "Druid Trainer", 3, 0.640, 0.751 },
        { "Quel'ana Quickgale", "Hunter Trainer", 3, 0.596, 0.727 },
        { "Quel'dora Quickgale", "Pet Trainer", 3, 0.596, 0.725 },
        { "Anathamaas Aetherwind", "Mage Trainer", 3, 0.659, 0.805 },
        { "Eltheen Nightbreeze", "Rogue Trainer", 3, 0.599, 0.725 },
        { "Sessaria Skystride", "Shaman Trainer", 3, 0.583, 0.786 },
        { "Seena Skybreaker", "Warrior Trainer", 3, 0.598, 0.729 },
        { "Iaadaria Bitterwind", "Alchemy Trainer", 3, 0.662, 0.796 },
        { "Valiena Swiftgale", "Alchemy Trainer", 3, 0.592, 0.762 },
        { "Daeann Steelwind", "Blacksmithing Trainer", 3, 0.654, 0.802 },
        { "Eaysaa Brightgust", "Enchanting Trainer", 3, 0.592, 0.763 },
        { "Emerii Tallgust", "Leatherworking Trainer", 3, 0.637, 0.807 },
        { "Othesia Evengale", "Tailoring Trainer", 3, 0.644, 0.811 },
        { "Syriel Nightrain", "Herbalism Trainer", 3, 0.578, 0.754 },
        { "Halavuul Cragwind", "Mining Trainer", 3, 0.654, 0.804 },
        { "Ishlee Breezewhisper", "Skinning Trainer", 3, 0.596, 0.760 },
        { "Nyalah Brightfire", "Cooking Trainer", 3, 0.606, 0.726 },
        { "Melasa Fairmend", "First Aid Trainer", 3, 0.630, 0.726 },
        { "Baelann Swiftcurrent", "Fishing Trainer", 3, 0.632, 0.756 },
        -- Shadowgale Forest
        { "Strange Hermit", "Engineering Trainer", 3, 0.540, 0.390 },
    },
    [2652] = {      -- Shen'dralas: the temple's ghosts
        { "Adarien", "Innkeeper", 3, 0.426, 0.701 },
        { "Naria", "Food Vendor", 3, 0.515, 0.724 },
        { "Arondel", "Drink Vendor", 3, 0.516, 0.724 },
        { "Kerelle", "Spirit Spirits", 3, 0.519, 0.737, "food" },
        { "Maralus", "Trade Goods", 3, 0.429, 0.788 },
    },
}
-- Forever has Zephras Isle twice, with the same bounds: 2665 is the other map.
local EXTRA_SAME = { [2665] = 2521 }
local extraCache = {}

-- Fishing spots by skill range: name, x, y, from skill, to skill. From the
-- Forever fishing guides the user collected (Method, Wowhead, Warcraft
-- Tavern, wow-professions; Dec 6, via a search summary, so spots are
-- approximate). A spot shows while your Fishing skill is in its range.
local FISH_SPOTS = {
    [1429] = { { "Crystal Lake, Goldshire", 0.476, 0.623, 1, 75 } },                 -- Elwynn Forest
    [1426] = { { "Iceflow Lake", 0.356, 0.404, 1, 75 } },                            -- Dun Morogh
    [1438] = { { "Rut'theran Village", 0.559, 0.935, 1, 75 } },                      -- Teldrassil
    [1411] = { { "South of Sen'jin Village", 0.532, 0.816, 1, 75 } },                -- Durotar
    [1412] = { { "Stonebull Lake", 0.446, 0.606, 1, 75 } },                          -- Mulgore
    [1420] = { { "Brightwater Lake", 0.672, 0.510, 1, 75 } },                        -- Tirisfal Glades
    [1455] = { { "Ironforge", 0.484, 0.064, 75, 150 } },
    [1458] = { { "Undercity", 0.808, 0.312, 75, 150 } },
    [1424] = { { "Southshore river", 0.504, 0.641, 75, 150 } },                      -- Hillsbrad Foothills
    [1434] = { { "Booty Bay docks", 0.276, 0.770, 150, 225 },                        -- Stranglethorn Vale
               { "Savage Coast (Blue Sailfin)", 0.295, 0.560, 225, 300 } },
    [1443] = { { "Desolace coast", 0.226, 0.726, 150, 225 },                          -- Desolace
               { "West coast (Sar'theris Striker)", 0.305, 0.525, 225, 300 } },
    [1445] = { { "Nat Pagle's island", 0.586, 0.600, 150, 225 } },                    -- Dustwallow Marsh
    [1444] = { { "Verdantis River (Feralas Ahi)", 0.635, 0.536, 225, 300 } },        -- Feralas
    [1435] = { { "East coast (Misty Reed Mahi-Mahi)", 0.940, 0.520, 225, 300 } },    -- Swamp of Sorrows
    [1446] = { { "Lost Rigger Cove (wreckage pools)", 0.680, 0.410, 300, 9999 } },   -- Tanaris
}
local fishCache = {}

-- Each zone's fishing level: the Classic minimum (Fishbringer's table,
-- github.com/Bruners/Fishbringer); every catch succeeds at that + 95, as in
-- Classic. Matches what the Forever guides give (Redridge 150, Desolace and
-- Stranglethorn 225, Feralas and Tanaris 300, starter zones 25). Zephras
-- Isle, Forever's starter island, is grouped with the starter zones.
local FISH_ZONE_MIN = {
    ["Dun Morogh"] = -70, ["Durotar"] = -70, ["Elwynn Forest"] = -70, ["Mulgore"] = -70,
    ["Teldrassil"] = -70, ["Tirisfal Glades"] = -70, ["Zephras Isle"] = -70,
    ["Orgrimmar"] = -20, ["Ironforge"] = -20, ["Stormwind City"] = -20, ["Thunder Bluff"] = -20,
    ["Darnassus"] = -20, ["Undercity"] = -20, ["The Barrens"] = -20, ["Darkshore"] = -20,
    ["Loch Modan"] = -20, ["Silverpine Forest"] = -20, ["Westfall"] = -20,
    ["Ashenvale"] = 55, ["Duskwood"] = 55, ["Hillsbrad Foothills"] = 55, ["Redridge Mountains"] = 55,
    ["Stonetalon Mountains"] = 55, ["Wetlands"] = 55,
    ["Alterac Mountains"] = 130, ["Arathi Highlands"] = 130, ["Desolace"] = 130, ["Dustwallow Marsh"] = 130,
    ["Stranglethorn Vale"] = 130, ["Swamp of Sorrows"] = 130, ["Thousand Needles"] = 130,
    ["Azshara"] = 205, ["Felwood"] = 205, ["Feralas"] = 205, ["The Hinterlands"] = 205, ["Moonglade"] = 205,
    ["Tanaris"] = 205, ["Un'Goro Crater"] = 205, ["Western Plaguelands"] = 205,
    ["Burning Steppes"] = 330, ["Deadwind Pass"] = 330, ["Eastern Plaguelands"] = 330,
    ["Silithus"] = 330, ["Winterspring"] = 330,
}
local FISH_FULL = 95     -- every catch succeeds this far above the zone's minimum
-- A zone's fishing level for your skill: the skill where every catch
-- succeeds, and "green" (you're there), "yellow" (fishable, some get away)
-- or "gray" (too hard); nil for zones without one.
local function FishZoneState(zone, skill)
    local min = FISH_ZONE_MIN[zone]
    if not min then return nil end
    local full = math.max(1, min + FISH_FULL)
    if skill >= full then return full, "green", min end
    if skill >= math.max(1, min) then return full, "yellow", min end
    return full, "gray", min
end

-- Pools you hover (any character): remembered where you stood, which is
-- close enough to find them again.
local POOL_WORDS = { "school", "debris", "wreckage", "flotsam", "swarm", "whimsyfin" }
local FISH_SAME = 40   -- yards: closer than this is the same pool
local function LearnPool(name)
    if not db or type(name) ~= "string" then return end
    -- A name the game never gives a pool: our own pin names ("Oily Blackmouth,
    -- Floating Debris +2"). Dec 13: hovering those pins on the world map taught
    -- "pools" where you stood, out on dry land.
    if name:find(",", 1, true) or name:find("%+%d") then return end
    local s = name:lower()
    local isPool = false
    for _, w in ipairs(POOL_WORDS) do if s:find(w, 1, true) then isPool = true end end
    if not isPool then return end
    local mapID, x, y = GetPlayerSpot()
    if not mapID then return end
    db.fishSpots = db.fishSpots or {}
    local list = db.fishSpots[mapID] or {}
    for _, spot in ipairs(list) do
        if YardsApart(mapID, x, y, spot[1], spot[2]) < FISH_SAME then return end
    end
    list[#list + 1] = { x, y, name }
    db.fishSpots[mapID] = list
    pinsDirty = true
end
-- Only a pool you point at in the world counts: the tooltip belongs to the
-- world (UIParent's default anchor) and the mouse is over the 3D world, not
-- over a window, the map or a bag. (Kept off the main chunk's locals: the
-- file is at Lua's limit of 200.)
AetherPathfinder_OverTheWorld = function(tip)
    local owner = tip.GetOwner and tip:GetOwner()
    if owner ~= UIParent and owner ~= WorldFrame then return false end
    local focus
    if GetMouseFoci then
        local foci = GetMouseFoci()
        focus = foci and foci[1]
    elseif GetMouseFocus then
        focus = GetMouseFocus()
    end
    return focus == nil or focus == WorldFrame
end
if GameTooltip and GameTooltip.HookScript then
    GameTooltip:HookScript("OnShow", function(tip)
        if InCombatLockdown() or (tip.GetUnit and tip:GetUnit()) then return end
        if not AetherPathfinder_OverTheWorld(tip) then return end   -- not map pins, bags or quests
        local line = _G.GameTooltipTextLeft1
        local text = line and line:GetText()
        if Readable(text) then pcall(LearnPool, text) end
    end)
end

-- A zone's name for the fishing table (nil if the game doesn't say).
local function ZoneName(mapID)
    local ok, info = pcall(C_Map.GetMapInfo, mapID)
    return ok and info and info.name or nil
end

-- Spots in a zone you can fish: bright where every catch succeeds, dimmed
-- where some get away (user, Dec 6: "at 100 I see nothing on the map"),
-- hidden where it's too hard. A spot for a later skill range (the Nat Pagle
-- fish) waits until you have that skill.
local function ForEachFishingSpot(mapID, fn)
    if not db or not mapID or not Shown("fishing") then return end
    local skill = Known().fishing
    if not skill then return end
    local zone = ZoneName(mapID)
    local full, state = FishZoneState(zone or "", skill)
    local dim = (state == "yellow") and 0.5 or nil
    -- the zone's fishing level on every spot's tooltip (user Dec 7: "I don't
    -- have that memorized"): green when every catch succeeds, gold when some
    -- get away, gray when it's too hard
    local levels
    if full then
        local min = math.max(1, FISH_ZONE_MIN[zone] or 1)
        local c = state == "green" and { 0.13, 0.9, 0.31 } or (state == "yellow" and { 1, 0.69, 0 } or { 0.55, 0.55, 0.6 })
        levels = {
            { string.format("Fishing %d here: every catch lands (you: %d)", full, skill), c[1], c[2], c[3] },
            { min > 1 and string.format("You can start fishing here at %d", min) or "You can fish here at any skill", 0.7, 0.7, 0.7 },
        }
    else
        levels = { { "This zone's fishing level isn't known yet", 0.6, 0.6, 0.6 } }
    end
    for _, e in ipairs(FISH_SPOTS[mapID] or {}) do
        if state ~= "gray" and skill >= e[4] then
            local obj = fishCache[e]
            if not obj then
                obj = { id = "fish:" .. e[1], name = e[1], x = e[2], y = e[3], exact = true, seed = true, faction = 3,
                        sub = e[5] >= 9999 and ("Fishing " .. e[4] .. "+") or ("Fishing " .. e[4] .. "-" .. e[5]),
                        cats = { fishing = true }, source = "Fishing spot from the WoW Forever guides" }
                fishCache[e] = obj
            end
            obj.dim, obj.lines = dim, levels
            fn(obj)
        end
    end
    -- pool spots from the Classic spawn data (AetherPathfinder_Fish.lua): shown
    -- whenever the zone isn't too hard (user Dec 7: none showed in Westfall)
    if state ~= "gray" then
        for i, e in ipairs((AetherPathfinder_FishPools or {})[mapID] or {}) do
            local obj = fishCache[e]
            if not obj then
                obj = { id = "fishpool:" .. mapID .. ":" .. i, name = e[1], x = e[2], y = e[3], exact = false, seed = true,
                        faction = 3, cats = { fishing = true },
                        sub = e[6] == "forever" and "Caught here in WoW Forever" or ("Fishing pools spawn here (" .. e[4] .. " spots)"),
                        source = e[6] == "forever" and "From Wowhead's WoW Forever map" or "From the game's pool spawn points" }
                fishCache[e] = obj
            end
            obj.dim, obj.lines = dim, levels
            fn(obj)
        end
    end
    for i, spot in ipairs((db.fishSpots or {})[mapID] or {}) do
        local key = mapID .. ":" .. i
        local obj = fishCache[key]
        if not obj or obj.x ~= spot[1] then
            obj = { id = "pool:" .. key, name = spot[3] or "Fishing pool", sub = "Fishing pool (seen before)",
                    x = spot[1], y = spot[2], exact = false, faction = 3, cats = { fishing = true } }
            fishCache[key] = obj
        end
        obj.lines = levels
        fn(obj)
    end
end
local mailCache = setmetatable({}, { __mode = "k" })   -- mailbox entry -> pin object

local function HasFlag(flags, bit)
    return flags % (bit * 2) >= bit
end

-- findToo: Find searches every built-in vendor by name and title, even one no
-- map filter covers (a hatter, a florist): it gets a find-only object with no
-- type (user Dec 22 08:49; kept in seedCache under "find", entry).
local function SeedObject(entry, findToo)
    local obj = seedCache[entry]
    if obj == false and findToo then
        seedCache.find = seedCache.find or setmetatable({}, { __mode = "k" })
        local f = seedCache.find[entry]
        if f == nil then
            local id, name, sub, _, faction, x, y = unpack(entry)
            f = (sub and sub ~= "" and x and y) and { id = id, name = name, sub = sub, cats = {}, x = x, y = y,
                exact = true, seed = true, faction = faction, findOnly = true } or false
            seedCache.find[entry] = f
        end
        return f or nil
    end
    if obj ~= nil then return obj or nil end
    local id, name, sub, flags, faction, x, y = unpack(entry)
    local cats = {}
    local main, forClass = Classify(sub, flags)
    if main then cats[main] = true end
    for _, pair in ipairs(FLAG_CATEGORY) do
        if HasFlag(flags or 0, pair[1]) then cats[pair[2]] = true end
    end
    if not next(cats) then
        seedCache[entry] = false     -- a vendor we don't have a filter for
        return findToo and SeedObject(entry, true) or nil
    end
    obj = { id = id, name = name, sub = (sub ~= "" and sub or nil), cats = cats,
            x = x, y = y, exact = true, seed = true, faction = faction, forClass = forClass }
    seedCache[entry] = obj
    return obj
end

local function MyFactionCode()
    local group = UnitFactionGroup("player")
    return (group == "Alliance" and 1) or (group == "Horde" and 2) or 3
end

-- Faction of each built-in NPC by id, for learned NPCs saved before they
-- kept their own faction (learned NPCs are account-wide, so Jay's Horde
-- NPCs showed on Soup's map; user, Nov 28: Krak in Brackenwall). Others by
-- AetherPathfinder_Sides, at the end of AetherPathfinder_Data.lua.
local seedFaction, seedTrainer
local function SeedFaction(id)
    if not seedFaction then
        seedFaction, seedTrainer = {}, {}
        for _, list in pairs(AetherPathfinder_Seed or {}) do
            for _, entry in ipairs(list) do
                if entry[1] and entry[5] then seedFaction[entry[1]] = entry[5] end
                if entry[1] and HasFlag(entry[4] or 0, 16) then seedTrainer[entry[1]] = true end
            end
        end
    end
    return seedFaction[id] or (AetherPathfinder_Sides and AetherPathfinder_Sides[id])
end

-- Calls fn(npc) for every NPC to show on a map: learned ones, then built-in
-- ones you haven't met yet (a learned NPC replaces its built-in copy).
-- Both only for your faction (or both factions), unless the other faction is on.
-- opts.find (Find an NPC): no fishing spots, and mailboxes whether or not
-- they're shown on the map.
local function ForEachNPC(mapID, fn, opts)
    local learned = db and mapID and db.npcs[mapID]
    if learned then
        local mine = MyFactionCode()
        for id, npc in pairs(learned) do
            npc.id = npc.id or id
            local side = SeedFaction(npc.id)
            npc.faction = npc.faction or side
            -- met, but its title doesn't say it trains (a Cook)
            if npc.cats and not npc.cats.prof and seedTrainer[npc.id] and Classify(npc.sub, 16) == "prof" then npc.cats.prof = true end
            local f = npc.faction
            if not f or f == 3 or f == mine or db.otherFaction then fn(npc) end
        end
    end
    local seed = db and db.useSeed and mapID and AetherPathfinder_Seed and AetherPathfinder_Seed[mapID]
    if seed then
        local mine = MyFactionCode()
        for _, entry in ipairs(seed) do
            local faction = entry[5]
            if not (learned and learned[entry[1]])
                    and (faction == 3 or faction == mine or db.otherFaction) then
                local obj = SeedObject(entry, opts and opts.find)
                if obj then fn(obj) end
            end
        end
    end
    if not (opts and opts.find) then ForEachFishingSpot(mapID, fn) end
    local extra = db and db.useSeed and mapID and EXTRA_NPCS[EXTRA_SAME[mapID] or mapID]
    if extra then
        local mine = MyFactionCode()
        for _, entry in ipairs(extra) do
            local name, sub, faction, x, y = entry[1], entry[2], entry[3], entry[4], entry[5]
            local met = false
            for _, npc in pairs(learned or {}) do if npc.name == name then met = true end end
            if not met and (faction == 3 or faction == mine or db.otherFaction) then
                local obj = extraCache[entry]
                if not obj then
                    local key, class = Classify(sub)
                    key = entry[6] or key
                    obj = key and { forClass = class, id = "extra:" .. name, name = name, sub = sub, cats = { [key] = true },
                                    x = x, y = y, exact = true, seed = true, faction = faction } or false
                    extraCache[entry] = obj
                end
                if obj then fn(obj) end
            end
        end
    end
    -- Mailboxes: built-in ones (your faction's unless the other faction is on), then learned ones.
    if db and mapID and (Shown("mail") or (opts and opts.find)) then
        local builtIn = db.useSeed and AetherPathfinder_Mailboxes and AetherPathfinder_Mailboxes[mapID]
        if builtIn then
            local mine = MyFactionCode()
            for _, entry in ipairs(builtIn) do
                if entry[2] == 3 or entry[2] == mine or db.otherFaction then
                    local obj = mailCache[entry]
                    if not obj then
                        obj = { id = "mail" .. entry[1] .. ":" .. entry[3], name = "Mailbox", cats = { mail = true },
                                x = entry[3], y = entry[4], exact = true, seed = true, faction = entry[2] }
                        mailCache[entry] = obj
                    end
                    fn(obj)
                end
            end
        end
        for i, spot in ipairs(db.mailboxes and db.mailboxes[mapID] or {}) do
            local obj = mailCache[spot]
            if not obj then
                obj = { id = "mail:" .. mapID .. ":" .. i, name = "Mailbox", cats = { mail = true },
                        x = spot[1], y = spot[2], exact = true }
                mailCache[spot] = obj
            end
            fn(obj)
        end
    end
end

-- NPCs learned while WoW put you on a different map level (a village map
-- inside a zone, or the zone around a village) show on this one too, moved
-- into its coordinates by world position. New zones in Forever (the starter
-- islands) have no built-in data, so everything there is learned, and the
-- village/zone split made markers come and go (user, Nov 27).
local relatedCache = {}
local function RelatedMaps(mapID)
    local cached = relatedCache[mapID]
    if cached then return cached end
    local list = {}
    local info = C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
    if info and info.mapType and info.mapType >= 3 then        -- zone or smaller only
        local up = info.parentMapID
        while up and up ~= 0 do                                -- the zone around it
            local pinfo = C_Map.GetMapInfo(up)
            if not pinfo or not pinfo.mapType or pinfo.mapType < 3 then break end
            list[#list + 1] = up
            up = pinfo.parentMapID
        end
        if C_Map.GetMapChildrenInfo then                       -- villages and areas inside it
            local ok, kids = pcall(C_Map.GetMapChildrenInfo, mapID, nil, true)
            for _, k in ipairs(ok and kids or {}) do
                if k.mapID and k.mapID ~= mapID and (not k.mapType or k.mapType >= 3) then list[#list + 1] = k.mapID end
            end
        end
    end
    relatedCache[mapID] = list
    return list
end

local movedCache = setmetatable({}, { __mode = "k" })   -- npc -> { [mapID] = copy or false }
local function MovedTo(npc, fromMap, toMap)
    local per = movedCache[npc]
    if not per then per = {}; movedCache[npc] = per end
    local hit = per[toMap]                    -- reused until the NPC's own spot changes
    if hit and hit.x0 == npc.x and hit.y0 == npc.y then return hit.copy or nil end
    local copy = false
    if npc.x and C_Map.GetWorldPosFromMapPos and C_Map.GetMapPosFromWorldPos and CreateVector2D then
        local ok, instance, world = pcall(C_Map.GetWorldPosFromMapPos, fromMap, CreateVector2D(npc.x, npc.y))
        if ok and instance and world and not IsSecret(world.x) then
            local ok2, _, pos = pcall(C_Map.GetMapPosFromWorldPos, instance, world, toMap)
            if ok2 and pos and not IsSecret(pos.x) then
                local x, y = pos:GetXY()
                if x and x >= 0 and x <= 1 and y >= 0 and y <= 1 then
                    copy = setmetatable({ x = x, y = y, movedFrom = fromMap }, { __index = npc })
                end
            end
        end
    end
    per[toMap] = { x0 = npc.x, y0 = npc.y, copy = copy }
    return copy or nil
end

-- Every NPC to show on this map: its own, then ones from related map levels
-- (each NPC once; learned spots on this map win).
local function ForEachOnMap(mapID, fn)
    local seen = {}
    ForEachNPC(mapID, function(npc)
        if npc.id then seen[npc.id] = true end
        fn(npc)
    end)
    for _, other in ipairs(RelatedMaps(mapID)) do
        ForEachNPC(other, function(npc)
            if npc.id and seen[npc.id] then return end
            local moved = MovedTo(npc, other, mapID)
            if moved then
                if npc.id then seen[npc.id] = true end
                fn(moved)
            end
        end)
    end
end

local function CountPins(mapID)
    local learned, builtIn = 0, 0
    ForEachOnMap(mapID, function(npc)
        if npc.seed then builtIn = builtIn + 1 else learned = learned + 1 end
    end)
    return learned, builtIn
end

-- Markers go above everything else on the map canvas. Zone maps carry layers
-- (explored-area overlays, flight paths, quest areas) that city maps don't.
-- Is this world map pin one of Blizzard's quest markers ("!", "?", objectives)?
-- (The shaded quest areas don't count: our icons go above those.)
local function IsQuestPin(child)
    local template = child.pinTemplate
    if type(template) == "string" then
        if template:find("Blob", 1, true) then return false end
        return template:find("Quest", 1, true) or template:find("Objective", 1, true) or false
    end
    return child.questID ~= nil
end

-- Our icons sit above the map and everything else on it, but just below the
-- quest markers, so a "!" or "?" is never hidden behind an NPC icon.
-- ...and below the player marker too (user Dec 14 11:42: on the continent map
-- it was under the weapon-master axes; with no quest markers there, ours went
-- above everything). The game's player marker: the group members pin.
local function PinLevel()
    local base, top, questFloor = canvas:GetFrameLevel(), canvas:GetFrameLevel(), nil
    for _, child in ipairs({ canvas:GetChildren() }) do
        if not child.isAetherPin then
            local level = child:GetFrameLevel()
            if level then
                local t = type(child.pinTemplate) == "string" and child.pinTemplate or ""
                if IsQuestPin(child) or t:find("GroupMember", 1, true) or t:find("UnitPosition", 1, true) then
                    if not questFloor or level < questFloor then questFloor = level end
                elseif level > top then
                    top = level
                end
            end
        end
    end
    if questFloor then
        return math.max(base + 1, math.min(top + 1, questFloor - 1))
    end
    return math.min(top + 20, 9000)
end

-- On a zone map, a badge in the corner: the zone's fishing level (the
-- skill where every catch succeeds), colored for your skill: green, you're
-- there; yellow, you can fish but some get away; gray, too hard for now
-- (user, Dec 6: on the zone maps, not the continent). Characters with
-- Fishing, while Fishing Spots is on.
local fishBadge
LayoutFishZones = function(mapID)
    local skill = db and Shown("fishing") and Known().fishing
    local zone = skill and mapID and ZoneName(mapID)
    local full, state = FishZoneState(zone or "", skill or 0)
    if not full then
        if fishBadge then fishBadge:Hide() end
        return
    end
    if not fishBadge then
        local b = CreateFrame("Frame", nil, scroll)
        b:SetSize(160, 20)
        b:SetPoint("TOPRIGHT", scroll, "TOPRIGHT", -8, -8)
        local edge = b:CreateTexture(nil, "BACKGROUND")
        edge:SetPoint("TOPLEFT", -1, 1); edge:SetPoint("BOTTOMRIGHT", 1, -1)
        edge:SetColorTexture(0.30, 0.65, 1, 0.7)
        local bg = b:CreateTexture(nil, "BORDER")
        bg:SetAllPoints(); bg:SetColorTexture(0.02, 0.05, 0.10, 0.90)
        local icon = b:CreateTexture(nil, "ARTWORK")
        icon:SetSize(14, 14); icon:SetPoint("LEFT", 4, 0)
        icon:SetTexture("Interface\\Icons\\Trade_Fishing")
        local fs = b:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        fs:SetPoint("LEFT", icon, "RIGHT", 5, 0)
        b.fs = fs
        b:EnableMouse(true)
        b:SetScript("OnEnter", function(self)
            GameTooltip:SetOwner(self, "ANCHOR_BOTTOMLEFT")
            GameTooltip:AddLine("Fishing in " .. (self.zone or ""), 1, 1, 1)
            GameTooltip:AddLine("Every catch succeeds at Fishing " .. self.full .. " (you: " .. self.skill .. ")", 0.8, 0.8, 0.8)
            if self.min and self.min > 0 then
                GameTooltip:AddLine("Below " .. self.min .. " you can't catch anything here", 0.6, 0.6, 0.6)
            end
            GameTooltip:Show()
        end)
        b:SetScript("OnLeave", function() GameTooltip:Hide() end)
        fishBadge = b
    end
    local b = fishBadge
    b.zone, b.full, b.skill, b.min = zone, full, skill, FISH_ZONE_MIN[zone]
    local col = state == "green" and "22e650" or (state == "yellow" and "ffd133" or "8c8c99")
    b.fs:SetText(string.format("Fishing |cff%s%d|r  (you: %d)", col, full, skill))
    b:SetWidth(b.fs:GetStringWidth() + 30)
    b:SetFrameLevel(math.min(PinLevel() + 10, 9999))
    b:Show()
end

-- WHERE ICONS GO (user, Dec 27 02:38-02:51; see AetherPathfinder_Arrange.lua):
-- main NPCs stay on their spots, an icon that covers a quest marker is nudged
-- just clear of it, and a lead line shows only when an icon ends up off its
-- own spot. The markers come from the map's own quest pins (world map) and
-- from AetherLedger (givers with a quest you can take, hand-ins of finished
-- quests, the log's map markers); the minimap draws its quest markers under
-- every addon icon and won't say where, so Ledger's list is all it has.
-- Your arrow pushes nothing (Dec 9 18:44, "fluid"): icons near it fade.
-- Half the width and height of each marker, measured on the minimap (Dec 27:
-- all were taken as 14 wide, so icons moved off a "!" they never touched).
-- One table: the file is near Lua's limit of 200 locals.
local SPOT = {
    MARK_W = { ["!"] = 2.5, ["?"] = 4 }, MARK_H = 6.5,
    ROUND = 5,                    -- the log's and the map's own round markers
    REACH = PIN_SIZE / 2 + 7,     -- a quest mark belongs to an NPC this near it
    NEAR_YARDS = 30,              -- this near you, a kind piles only where its icons hide each other
    RING = PILE_STEP * 2,         -- a pile's last ring, up and left of its icon
    COUNT = PIN_SIZE * 0.38, COUNT_HALF = BUBBLE / 2,   -- its count, down and right
    MAIN_FADE = 0.8, FADE = 0.35, -- the faintest a main icon, and any other, gets under your arrow
}
function SPOT.Mark(o, x, y, kind)
    o.x, o.y, o.kind, o.quest = x, y, kind, true
    o.hw = kind and SPOT.MARK_W[kind] or SPOT.ROUND
    o.hh = kind and SPOT.MARK_H or SPOT.ROUND
    return o
end
local GLIDE = 0.3                     -- share of the way a minimap icon moves per frame
local function ArrowFade(dx, dy, main)  -- icons under your arrow fade, never move
    local d = math.sqrt(dx * dx + dy * dy)
    return math.max(main and SPOT.MAIN_FADE or SPOT.FADE, math.min(1, (d - 4) / 16))
end
local QUEST_SPOT = 5                  -- an NPC this near a quest marker is "on" it
local Arrange = AetherPathfinder_Arrange and AetherPathfinder_Arrange.Arrange

-- The zone map a map belongs to (a town map's zone), where Ledger's data is.
local function ZoneMapOf(mapID)
    for _ = 1, 5 do
        local info = mapID and C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
        if not info then return mapID end
        if not info.mapType or info.mapType <= 3 or not info.parentMapID or info.parentMapID == 0 then return mapID end
        mapID = info.parentMapID
    end
    return mapID
end

local function LedgerMarks(mapID)
    local api = AetherLedger_API and AetherLedger_API.QuestMarks
    if not (api and mapID) then return nil end
    local ok, list = pcall(api, mapID)
    return ok and type(list) == "table" and list or nil
end

-- Gives each quest mark ("?" or "!") to the NPC nearest it, within reach
-- ("?" wins: it's yours to hand in). Nearest, not every NPC in reach: when
-- zoomed out, a whole inn sits within a marker's reach.
local function MarkItems(items, obstacles)
    for _, it in ipairs(items) do it.mark = nil end
    for _, o in ipairs(obstacles) do
        if o.kind then
            local best, bestD = nil, SPOT.REACH * SPOT.REACH
            for _, it in ipairs(items) do
                local dx, dy = o.x - it.x, o.y - it.y
                local d = dx * dx + dy * dy
                if d < bestD then best, bestD = it, d end
            end
            if best and best.mark ~= "?" then best.mark = o.kind end
        end
    end
end

-- Orders a pile: the NPC with your quest on top, then by filter order.
local function SortPile(list)
    table.sort(list, function(a, b)
        if (a.mark ~= nil) ~= (b.mark ~= nil) then return a.mark ~= nil end
        if a.cat.order ~= b.cat.order then return a.cat.order < b.cat.order end
        return (a.npc.name or "") < (b.npc.name or "")
    end)
end

-- Draws the arranged groups on a set of pins. getPin(i) gives the i-th pin;
-- place(pin, x, y) puts it; lead(pin, x, y, tx, ty) draws its line.
-- Returns how many pins it used. wasMoved is refilled for the next pass.
local function DrawGroups(items, obstacles, groups, n, getPin, place, lead, wasMoved, alphaOf, fadeAt, glide)
    for k in pairs(wasMoved) do wasMoved[k] = nil end
    MarkItems(items, obstacles)
    local glowing = 0
    for k = 1, n do
        local g = groups[k]
        local pin = getPin(k)
        pin:SetFrameLevel(g.kin and pin.mainLevel or pin.restLevel)   -- main icons on top
        local list = pin.members or {}
        for j = #list, 1, -1 do list[j] = nil end
        for j, idx in ipairs(g.members) do
            list[j] = items[idx]
        end
        if #list > 1 then SortPile(list) end
        pin.members = list
        local top = list[1]
        pin.npc = top.npc
        Paint(pin, top.cat, top.npc)
        if #list > 1 then
            -- a pile blinks red if any NPC in it needs discovering
            local alert, new, tint = false, false, nil
            for _, it in ipairs(list) do
                if NeedsDiscovery(it.npc) then alert = true end
                local shine = NPCGo.Shine(it.npc)
                if shine then
                    if new ~= "new" then new = shine end
                    tint = tint or NPCGo.Tint(it.npc)
                end
            end
            SetBlinking(pin, alert)
            NPCGo.Glow(pin, new, tint)
        end
        -- all one kind (Dec 10: "why stack the auctioneer ... show it as a
        -- single icon"): a plain icon, no rings or count; hover lists them
        local same = g.kin ~= nil and #list > 1
        if same then for _, it in ipairs(list) do if it.mark then same = false end end end
        pin.sameKind = same or nil
        NPCGo.Raise(pin)
        SetPile(pin, same and 1 or #list)
        local x, y = g.x, g.y
        if glide then
            -- glide toward the spot; a pin showing someone new jumps there
            local key = top.key
            if pin.glideKey == key and pin.gx then
                x, y = pin.gx + (x - pin.gx) * glide, pin.gy + (y - pin.gy) * glide
            end
            pin.glideKey, pin.gx, pin.gy = key, x, y
        end
        place(pin, x, y)
        glowing = NPCGo.Lit(glowing, pin, x, y)
        if g.moved and g.key ~= nil then wasMoved[g.key] = true end
        if g.off then
            -- a quest giver: the "?" (or "!") marks the spot, so no dot on it
            local onQuest = false
            for _, o in ipairs(obstacles) do
                if o.quest then
                    local dx, dy = o.x - g.tx, o.y - g.ty
                    if dx * dx + dy * dy < QUEST_SPOT * QUEST_SPOT then onQuest = true; break end
                end
            end
            lead(pin, x, y, g.tx, g.ty, onQuest)
        else
            HideLead(pin)
        end
        pin:SetAlpha((alphaOf and alphaOf(list) or 1) * (fadeAt and fadeAt(x, y, g.kin ~= nil) or 1))
        pin:Show()
    end
    NPCGo.Share(glowing)
    return n
end

-- ---------- world map ----------
local worldItems, worldObstacles, worldMoved = {}, {}, {}
local worldScale = 1

local function WorldAlpha(list)
    local a = 1
    for _, it in ipairs(list) do a = math.min(a, (it.npc and it.npc.dim) or 1) end
    return a
end

-- Lays the collected NPCs out again: where the quest markers and your arrow
-- are now (you can move with the map open, and the map adds its quest pins
-- after ours).
local function ArrangeWorld()
    if not (mapFrame and canvas) then return end
    local w, h = canvas:GetWidth(), canvas:GetHeight()
    local scale = worldScale
    local W, H = w / scale, h / scale                  -- the map in icon units
    for i = #worldObstacles, 1, -1 do worldObstacles[i] = nil end
    local function Add(x, y, kind)
        worldObstacles[#worldObstacles + 1] = SPOT.Mark({}, x, y, kind)
    end
    -- the map's own quest pins, in icon units from the canvas's top left
    local left, top = canvas:GetLeft(), canvas:GetTop()
    local cs = canvas:GetEffectiveScale()
    if left and top and cs and cs > 0 then
        for _, child in ipairs({ canvas:GetChildren() }) do
            if not child.isAetherPin and child:IsShown() and IsQuestPin(child) then
                local x, y = child:GetCenter()
                if x and not IsSecret(x) then
                    local es = child:GetEffectiveScale()
                    Add((x * es - left * cs) / (cs * scale), (top * cs - y * es) / (cs * scale))
                end
            end
        end
    end
    local mapID = mapFrame:GetMapID()
    for _, m in ipairs(LedgerMarks(mapID) or {}) do Add(m.x * W, m.y * H, m.kind) end
    local ax, ay
    local pos = mapID and C_Map.GetPlayerMapPosition(mapID, "player")
    if pos and not IsSecret(pos.x) then
        local px, py = pos:GetXY()
        if px and not (px == 0 and py == 0) then ax, ay = px * W, py * H end
    end
    local half = PIN_SIZE / 2
    local level = PinLevel()
    local restLevel = math.min(level, math.max(canvas:GetFrameLevel() + 1, level - 3))   -- a pile's count is 2 above its icon
    local groups, n = Arrange(worldItems, worldObstacles, {
        size = PIN_SIZE, wasMoved = worldMoved, up = -1, ring = SPOT.RING, count = SPOT.COUNT, countHalf = SPOT.COUNT_HALF,
        inside = function(x, y) return x >= half and y >= half and x <= W - half and y <= H - half end,
    })
    usedPins = DrawGroups(worldItems, worldObstacles, groups, n,
        function(i)
            local pin = GetPin(i)
            pin:SetScale(scale)
            pin.mainLevel, pin.restLevel = level, restLevel
            return pin
        end,
        function(pin, x, y)
            pin:ClearAllPoints()
            pin:SetPoint("CENTER", canvas, "TOPLEFT", x, -y)
        end,
        function(pin, x, y, tx, ty, onQuest) ShowLead(pin, canvas, "TOPLEFT", x, -y, tx, -ty, scale, onQuest) end,
        worldMoved, WorldAlpha, ax and function(x, y, main) return ArrowFade(x - ax, y - ay, main) end)
    for i = usedPins + 1, #pins do SetBlinking(pins[i], false); HideLead(pins[i]); pins[i]:Hide() end
end

local function LayoutPins()
    for i = #worldItems, 1, -1 do worldItems[i] = nil end
    local mapID = mapFrame:GetMapID()
    local w, h = canvas:GetWidth(), canvas:GetHeight()
    worldScale = 1 / GetCanvasScale()   -- keeps pins the same size when you zoom
    if db and mapID and w > 0 and h > 0 then
        ForEachOnMap(mapID, function(npc)
            local cat = npc.x and MainCategory(npc)
            if cat then
                worldItems[#worldItems + 1] = { npc = npc, cat = cat, key = npc.id or npc.name, kin = cat.keep and cat.key or nil,
                    x = npc.x * w / worldScale, y = npc.y * h / worldScale }
            end
        end)
    end
    if Arrange then ArrangeWorld() end
    LayoutFishZones(mapID)
    lastMapID, lastScale, pinsDirty = mapID, GetCanvasScale(), false
end

ShowPileTooltip = function(pin)
    local list = pin.members
    GameTooltip:SetOwner(pin, pin.tooltipAnchor or "ANCHOR_RIGHT")
    if pin.sameKind then
        local c = list[1].cat.text or list[1].cat.color
        GameTooltip:AddLine(LabelFor(list[1].cat) .. " (" .. #list .. ")", c[1], c[2], c[3])
        for _, it in ipairs(list) do
            GameTooltip:AddLine(it.npc.name or "?", 1, 1, 1)
            for _, line in ipairs(NPCGo.News(it.npc) or {}) do GameTooltip:AddLine("  " .. line, 0.3, 0.65, 1) end
        end
        if pin.world then NPCGo.Hint(true, pin) end
        GameTooltip:Show()
        return
    end
    GameTooltip:AddLine(#list .. " here", AE_BLUE[1], AE_BLUE[2], AE_BLUE[3])
    for _, it in ipairs(list) do
        local name = it.npc.name or "?"
        if it.mark then name = name .. "  |cffffb000" .. it.mark .. "|r" end
        local c = it.cat.text or it.cat.color
        GameTooltip:AddDoubleLine(name, LabelFor(it.cat), 1, 1, 1, c[1], c[2], c[3])
        for _, line in ipairs(NPCGo.News(it.npc) or {}) do GameTooltip:AddLine("  " .. line, 0.3, 0.65, 1) end
    end
    if pin.world then NPCGo.Hint(true, pin) end
    GameTooltip:Show()
end

-- ==========================================
-- FILTER BUTTON ON THE WORLD MAP
-- ==========================================

local function ColorText(cat)
    local c = cat.text or cat.color
    return string.format("|cff%02x%02x%02x%s|r", c[1] * 255, c[2] * 255, c[3] * 255, LabelFor(cat))
end

local function ClassChoiceText()
    local choice = ClassChoice()
    if choice == "AUTO" or not CLASS_BY_TOKEN[choice] then
        return "Auto (" .. ClassName(SelectedClass()) .. ")"
    end
    return ClassName(choice)
end

local function SetAll(value)
    for _, cat in ipairs(CATEGORIES) do
        if Fits(cat.key) or db.allTypes then SetShown(cat.key, value) end
    end
    pinsDirty = true
end

local function OpenFilterMenu(owner)
    if not db then return end
    MenuUtil.CreateContextMenu(owner, function(_, root)
        if AetherPathfinder_Find then
            root:CreateButton("|cffffb000Find an NPC...|r", function() AetherPathfinder_Find() end)
            root:CreateDivider()
        end
        root:CreateTitle("Show on Map")
        local classMenu = root:CreateButton("Class: " .. ClassChoiceText())
        classMenu:CreateRadio("Auto (your character's class)",
            function() return ClassChoice() == "AUTO" end,
            function() SetClassChoice("AUTO") end)
        for _, c in ipairs(CLASS_LIST) do
            classMenu:CreateRadio(ClassName(c.token),
                function() return ClassChoice() == c.token end,
                function() SetClassChoice(c.token) end)
        end
        for _, cat in ipairs(CATEGORIES) do
            if Fits(cat.key) or db.allTypes then
                root:CreateCheckbox(ColorText(cat),
                    function() return Shown(cat.key) end,
                    function() SetShown(cat.key, not Shown(cat.key)) end)
            end
        end
        root:CreateDivider()
        root:CreateButton("Show All", function() SetAll(true) end)
        root:CreateButton("Hide All", function() SetAll(false) end)
        root:CreateDivider()
        root:CreateCheckbox("Show NPCs my class doesn't use",
            function() return db.allTypes end,
            function() db.allTypes = not db.allTypes or nil; pinsDirty = true end)
        root:CreateCheckbox("NPCs you haven't met yet (built-in list)",
            function() return db.useSeed end,
            function() db.useSeed = not db.useSeed; pinsDirty = true end)
        root:CreateCheckbox("Show the other faction's NPCs",
            function() return db.otherFaction end,
            function() db.otherFaction = not db.otherFaction; pinsDirty = true end)
        root:CreateCheckbox("Show on the minimap",
            function() return db.minimap end,
            function() db.minimap = not db.minimap; rebuildIn = 0 end)
        root:CreateDivider()
        local learned, builtIn = CountPins(mapFrame:GetMapID())
        root:CreateTitle(learned .. " learned, " .. builtIn .. " built-in on this map")
    end)
end

local mapReady = false

SetupMap = function()
    if mapReady then return end
    local wm = WorldMapFrame
    local sc = wm and wm.ScrollContainer
    local child = sc and sc.Child
    if not child then return end      -- the world map isn't loaded yet; try again later
    mapFrame, scroll, canvas = wm, sc, child
    mapReady = true

    local button = AetherButton(mapFrame, "AetherPathfinderButton", true)
    button:SetSize(56, 20)
    button:SetText("NPCs")
    button:SetPoint("TOPLEFT", scroll, "TOPLEFT", 8, -8)
    button:SetFrameLevel(math.min(PinLevel() + 10, 9999))
    button:SetScript("OnClick", OpenFilterMenu)
    button:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine("AetherPathfinder", 0.3, 0.7, 1)
        GameTooltip:AddLine("Choose which NPCs to highlight.", 1, 1, 1)
        GameTooltip:AddLine("Built-in locations come from QuestieDB. NPCs you talk to "
            .. "are added too, including ones in new Forever zones.", 0.7, 0.7, 0.7, true)
        GameTooltip:Show()
    end)
    button:SetScript("OnLeave", function() GameTooltip:Hide() end)

    -- Find, beside NPCs: the Find an NPC window in one click (user Dec 16
    -- 06:14, mock/npc_find_button.py)
    local find = AetherButton(mapFrame, "AetherPathfinderFindButton", true)
    find:SetSize(64, 20)
    find:SetText("Find")
    local fs = find:GetFontString()
    if fs then fs:ClearAllPoints(); fs:SetPoint("CENTER", find, "CENTER", 7, 0) end
    local mag = find:CreateTexture(nil, "OVERLAY")
    mag:SetTexture("Interface\\Common\\UI-Searchbox-Icon")
    mag:SetSize(12, 12)
    mag:SetVertexColor(1, 0.69, 0)
    if fs then mag:SetPoint("RIGHT", fs, "LEFT", -3, -1) else mag:SetPoint("LEFT", find, "LEFT", 8, 0) end
    find:SetPoint("LEFT", button, "RIGHT", 4, 0)
    find:SetFrameLevel(button:GetFrameLevel())
    find:SetScript("OnClick", function() if AetherPathfinder_Find then AetherPathfinder_Find() end end)
    find:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOMRIGHT")
        GameTooltip:AddLine("Find an NPC", 1, 1, 1)
        GameTooltip:AddLine("Search by name or job, nearest first, and get directions there.", 0.7, 0.7, 0.7, true)
        GameTooltip:Show()
    end)
    find:SetScript("OnLeave", function() GameTooltip:Hide() end)

    -- Some maps (cities) put a small Blizzard button in the same top-left
    -- corner (user Dec 16 06:17 screenshot, Ironforge). Then NPCs and Find
    -- stack under it, NPCs on top (user 06:21: "stack both under the blizz
    -- button"); without it they sit side by side in the corner.
    local layout
    local function Place(under)                 -- under: { x, y } below the Blizzard button, or nil
        local key = under and (math.floor(under[1] + 0.5) .. ":" .. math.floor(under[2] + 0.5)) or "row"
        if key == layout then return end
        layout = key
        button:ClearAllPoints(); find:ClearAllPoints()
        if under then
            button:SetSize(64, 20)
            button:SetPoint("TOPLEFT", scroll, "TOPLEFT", under[1], under[2])
            find:SetPoint("TOPLEFT", button, "BOTTOMLEFT", 0, -4)
        else
            button:SetSize(56, 20)
            button:SetPoint("TOPLEFT", scroll, "TOPLEFT", 8, -8)
            find:SetPoint("LEFT", button, "RIGHT", 4, 0)
        end
    end
    local function ClearOfBlizzard()
        local sl, st = scroll:GetLeft(), scroll:GetTop()
        if not (sl and st) then return end
        local se = scroll:GetEffectiveScale()
        local reach = (8 + 56 + 4 + 64 + 6) * se          -- our two buttons side by side
        local found
        local function Look(f)
            if not f or f == button or f == find or f == scroll or not f.IsVisible or not f:IsVisible() then return end
            local l, r, t, b = f:GetLeft(), f:GetRight(), f:GetTop(), f:GetBottom()
            if not (l and r and t and b) then return end
            local fe = f:GetEffectiveScale()
            l, r, t, b = l * fe, r * fe, t * fe, b * fe
            if r - l > 70 * se or t - b > 70 * se then return end              -- only small things
            -- only things you can click: AetherCoords' cursor readout (a small
            -- panel on the map that follows the mouse) made NPCs and Find
            -- jump out from under the cursor (user Dec 22 08:49 clip)
            if f.IsMouseEnabled then
                local okm, on = pcall(f.IsMouseEnabled, f)
                if okm and not on then return end
            end
            if f.GetFrameStrata then
                local oks, st2 = pcall(f.GetFrameStrata, f)
                if oks and st2 == "TOOLTIP" then return end
            end
            if l < sl * se + reach and r > sl * se and b < st * se - 4 * se and t > st * se - 40 * se then
                -- in scroll units: its left edge, and just below its bottom
                local x, y = math.max(4, (l - sl * se) / se), -((st * se - b) / se) - 4
                if not found or y < found[2] then found = { x, y } end
            end
        end
        for _, f in ipairs(mapFrame.overlayFrames or {}) do Look(f) end
        for _, f in ipairs({ mapFrame:GetChildren() }) do Look(f) end
        for _, f in ipairs({ scroll:GetChildren() }) do if f ~= canvas then Look(f) end end
        Place(found)
    end
    if AetherPathfinder_API then AetherPathfinder_API._ClearCorner = ClearOfBlizzard end   -- for tests

    -- Re-place the pins when the map changes, you zoom, or a filter or NPC changes.
    local sinceCheck, arrangeIn = 0, 0
    mapFrame:HookScript("OnUpdate", function(_, elapsed)
        sinceCheck = sinceCheck + elapsed
        if sinceCheck < 0.1 then return end
        sinceCheck = 0
        if pinsDirty or mapFrame:GetMapID() ~= lastMapID
                or math.abs(GetCanvasScale() - (lastScale or 0)) > 0.001 then
            LayoutPins()
            ClearOfBlizzard()
            arrangeIn = 0.25
        else
            -- again a few times a second: you move, the map adds quest pins
            arrangeIn = arrangeIn - 0.1
            if arrangeIn <= 0 then
                arrangeIn = 0.25
                if Arrange then ArrangeWorld() end
                ClearOfBlizzard()
            end
        end
    end)
    mapFrame:HookScript("OnShow", function() pinsDirty = true end)
end

SetupMap()   -- the world map may already be loaded

-- ==========================================
-- MINIMAP MARKERS
-- ==========================================
-- The same markers as the world map, drawn around you on the minimap. They
-- follow you as you move, turn with the minimap when "Rotate Minimap" is on,
-- scale with the minimap zoom, and are hidden past the minimap's edge.

-- Minimap diameter in yards at each zoom level (0 = most zoomed out).
local MINIMAP_YARDS = {
    outdoor = { [0] = 466 + 2/3, 400, 333 + 1/3, 266 + 2/3, 200, 133 + 1/3 },
    indoor  = { [0] = 300, 240, 180, 120, 80, 50 },
}
local NEARBY_YARDS = 1000      -- NPCs farther than this aren't considered at all

local miniPins, miniUsed = {}, 0
local nearby = {}              -- { npc, cat, wx, wy } for NPCs near you
local worldCache = setmetatable({}, { __mode = "k" })   -- npc -> { instance, x, y } or false
local function WorldPos(mapID, x, y)
    if not (C_Map.GetWorldPosFromMapPos and CreateVector2D) then return nil end
    local ok, instance, pos = pcall(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(x, y))
    if not ok or not pos or IsSecret(pos.x) then return nil end
    return instance, pos.x, pos.y
end

local function NpcWorldPos(mapID, npc)
    local cached = worldCache[npc]
    if cached == nil then
        local instance, x, y = WorldPos(mapID, npc.x, npc.y)
        cached = instance and { instance, x, y } or false
        worldCache[npc] = cached
    end
    if cached then return cached[1], cached[2], cached[3] end
end

-- Where you are in world yards, or nil where WoW doesn't say (some instances).
local function PlayerWorldPos()
    local mapID = C_Map.GetBestMapForUnit("player")
    if not mapID then return nil end
    local pos = C_Map.GetPlayerMapPosition(mapID, "player")
    if not pos or IsSecret(pos.x) then return nil end
    local px, py = pos:GetXY()
    if not px or (px == 0 and py == 0) then return nil end
    return WorldPos(mapID, px, py)
end

local function GetMiniPin(i)
    local pin = miniPins[i]
    if pin then return pin end
    pin = MakePin(Minimap)
    pin.tooltipAnchor = "ANCHOR_LEFT"    -- the minimap sits at the right edge of the screen
    pin.mainLevel = Minimap:GetFrameLevel() + 5
    pin.restLevel = pin.mainLevel - 3     -- a pile's count is 2 above its icon
    miniPins[i] = pin
    return pin
end

local function HideMiniPins(from)
    for i = from or 1, #miniPins do
        SetBlinking(miniPins[i], false); HideLead(miniPins[i]); miniPins[i]:Hide()
    end
end

-- Every map that has NPCs to show (learned or built in).
local function AllMapIDs()
    local maps = {}
    for mapID in pairs(db.npcs) do maps[mapID] = true end
    if db.useSeed then for mapID in pairs(EXTRA_NPCS) do maps[mapID] = true end end
    if db.useSeed and AetherPathfinder_Seed then
        for mapID in pairs(AetherPathfinder_Seed) do maps[mapID] = true end
    end
    return maps
end

-- While a flight map is open, WoW lists the flight paths this character knows
-- (positions are on the flight map, usually the continent). Each one is matched
-- to the nearest flight master marker, by distance in yards.
local MATCH_YARDS = 120
local TWIN_YARDS = 40
local talkedNow = {}     -- flight masters you're standing at right now (MarkTalkedTo)
local lastFlightSync = { listed = 0, placed = 0, matched = 0, mapID = nil, method = "none yet" }

-- Known flight paths on the open flight map: list of { x, y } on taxiMapID.
local function ReadTaxiNodes()
    local taxiMapID = GetTaxiMapID and GetTaxiMapID()
    if not taxiMapID or taxiMapID == 0 then
        local here = C_Map.GetBestMapForUnit("player")
        while here do                         -- fall back to the continent you're on
            local info = C_Map.GetMapInfo(here)
            if not info or info.mapType == 2 or not info.parentMapID or info.parentMapID == 0 then break end
            here = info.parentMapID
        end
        taxiMapID = here
    end
    local list, method = {}, "none"
    if taxiMapID and C_TaxiMap and C_TaxiMap.GetAllTaxiNodes then
        local ok, nodes = pcall(C_TaxiMap.GetAllTaxiNodes, taxiMapID)
        if ok and type(nodes) == "table" and #nodes > 0 then
            method = "C_TaxiMap"
            -- The list can include points you can't fly to (greyed out, not yet
            -- discovered): only Current and Reachable count as known (user,
            -- Nov 28: the Ledger planned flights to paths Soup hadn't unlocked).
            local UNREACHABLE = (Enum and Enum.FlightPathState and Enum.FlightPathState.Unreachable) or 2
            for _, node in ipairs(nodes) do
                local pos = node.position
                if pos and not IsSecret(pos.x) and node.state ~= UNREACHABLE then list[#list + 1] = { pos.x, pos.y } end
            end
        end
    end
    if #list == 0 and NumTaxiNodes and TaxiNodePosition then
        method = "TaxiNode"
        for i = 1, NumTaxiNodes() or 0 do
            local kind = TaxiNodeGetType and TaxiNodeGetType(i)
            if kind == "CURRENT" or kind == "REACHABLE" or not TaxiNodeGetType then   -- not NONE / DISTANT
                local x, y = TaxiNodePosition(i)
                if x and not IsSecret(x) then list[#list + 1] = { x, y } end
            end
        end
    end
    return taxiMapID, list, method
end

local function DoFlightSync()
    if not db then return end
    local taxiMapID, nodes, method = ReadTaxiNodes()
    local stats = { listed = #nodes, placed = 0, matched = 0, mapID = taxiMapID, method = method,
                    talk = lastFlightSync.talk }
    lastFlightSync = stats
    if #nodes == 0 or not taxiMapID then return end

    -- Every flight master marker with its spot in world yards.
    local masters, seen = {}, {}
    for mapID in pairs(AllMapIDs()) do
        ForEachNPC(mapID, function(npc)
            if npc.cats.flight and npc.id and npc.x and not seen[npc.id] then
                local inst, wx, wy = NpcWorldPos(mapID, npc)
                if inst then
                    seen[npc.id] = true
                    masters[#masters + 1] = { id = npc.id, inst = inst, x = wx, y = wy }
                end
            end
        end)
    end

    local known = KnownFlights()
    local seenNow, mapInst = {}, nil
    for _, node in ipairs(nodes) do
        local inst, wx, wy = WorldPos(taxiMapID, node[1], node[2])
        if inst then
            mapInst = mapInst or inst
            stats.placed = stats.placed + 1
            local best, bestDist
            for _, m in ipairs(masters) do
                if m.inst == inst then
                    local dist = (m.x - wx) ^ 2 + (m.y - wy) ^ 2
                    if not bestDist or dist < bestDist then best, bestDist = m, dist end
                    -- a built-in marker and a learned copy can sit on one spot
                    if dist < TWIN_YARDS ^ 2 then seenNow[m.id] = true end
                end
            end
            if best and bestDist < MATCH_YARDS ^ 2 then
                seenNow[best.id] = true
                stats.matched = stats.matched + 1
            end
        end
    end
    -- The flight map is the full truth for this continent: paths it doesn't
    -- list as flyable aren't known (this also clears ones an older version
    -- marked by mistake). Only when the read matched something, so a failed
    -- read never wipes the list.
    if stats.matched > 0 and mapInst then
        for _, m in ipairs(masters) do
            if m.inst == mapInst then
                if seenNow[m.id] then known[m.id] = true
                elseif known[m.id] and not talkedNow[m.id] then known[m.id] = nil; stats.cleared = (stats.cleared or 0) + 1 end
            end
        end
    end
    pinsDirty = true
    rebuildIn = 0
end

-- The flight master you're talking to is discovered. Marked by its NPC id and,
-- in case that id is hidden or differs from the built-in data, every flight
-- master marker within TALK_YARDS of where you stand.
local TALK_YARDS = 40

local function MarkTalkedTo(npcID, guid)
    wipe(talkedNow)
    if npcID then talkedNow[npcID] = true end
    local talk = { id = npcID, guidReadable = Readable(guid) and true or false }
    lastFlightSync.talk = talk
    if npcID then MarkFlightKnown(npcID) end
    local instance, px, py = PlayerWorldPos()
    talk.havePos = instance and true or false
    if not instance then return end
    local best, bestDist
    for mapID in pairs(AllMapIDs()) do
        ForEachNPC(mapID, function(npc)
            if npc.cats.flight and npc.id and npc.x then
                local inst, wx, wy = NpcWorldPos(mapID, npc)
                if inst == instance then
                    local dist = (wx - px) ^ 2 + (wy - py) ^ 2
                    -- Every marker this close is this flight master (the built-in
                    -- one and a learned copy can sit on top of each other).
                    if dist < TALK_YARDS ^ 2 then MarkFlightKnown(npc.id); talkedNow[npc.id] = true end
                    if not bestDist or dist < bestDist then best, bestDist = npc, dist end
                end
            end
        end)
    end
    if best then
        talk.nearest, talk.nearestYards = best.name, math.sqrt(bestDist)
        talk.nearestID, talk.idMatches = best.id, (best.id == npcID)
    end
end

SyncFlightPaths = function(npcID, guid)
    MarkTalkedTo(npcID, guid)
    DoFlightSync()
    -- The flight map can fill in a moment after it opens; read it again shortly.
    if C_Timer and C_Timer.After then C_Timer.After(0.5, DoFlightSync) end
end

-- Collects the NPCs (from every map) within NEARBY_YARDS of you.
local questNear = {}           -- { wx, wy } of quest markers near you (QUEST MARKERS ON TOP)
local function RebuildNearby()
    wipe(nearby)
    wipe(questNear)
    if not db or not db.minimap then return end
    local instance, px, py = PlayerWorldPos()
    if not instance then return end
    local zone = ZoneMapOf(C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player"))
    for _, m in ipairs(LedgerMarks(zone) or {}) do
        local inst, wx, wy = WorldPos(zone, m.x, m.y)
        if inst == instance and math.abs(wx - px) < NEARBY_YARDS and math.abs(wy - py) < NEARBY_YARDS then
            questNear[#questNear + 1] = { wx = wx, wy = wy, kind = m.kind }
        end
    end
    local seen = {}
    for mapID in pairs(AllMapIDs()) do
        ForEachNPC(mapID, function(npc)
            local key = npc.id or npc
            if seen[key] or not npc.x then return end
            local cat = MainCategory(npc)
            if not cat then return end
            local inst, wx, wy = NpcWorldPos(mapID, npc)
            if inst == instance and math.abs(wx - px) < NEARBY_YARDS and math.abs(wy - py) < NEARBY_YARDS then
                seen[key] = true
                nearby[#nearby + 1] = { npc = npc, cat = cat, wx = wx, wy = wy }
            end
        end)
    end
end

local function MinimapDiameter()
    if C_Minimap and C_Minimap.GetViewRadius then
        local ok, r = pcall(C_Minimap.GetViewRadius)
        if ok and r and r > 0 then return r * 2 end
    end
    local zoom = Minimap:GetZoom() or 0
    local list = (IsIndoors and IsIndoors()) and MINIMAP_YARDS.indoor or MINIMAP_YARDS.outdoor
    return list[zoom] or list[0]
end

-- Reused every layout (30 times a second): no new tables per frame.
local miniItems, miniObstacles, miniMoved = {}, {}, {}
local function Slot(list, i)
    local t = list[i]
    if not t then t = {}; list[i] = t end
    return t
end

-- This frame's view (set at the top of each layout), so the helpers below are
-- made once, not 30 times a second (Dec 9 cleanup). One table: the file is
-- near Lua's limit of 200 locals.
local MV = { px = 0, py = 0, perYard = 1, round = true, limit = 0 }
function MV.ToMini(wx, wy)
    -- World x points north and world y points west.
    local east, north = (MV.py - wy) * MV.perYard, (wx - MV.px) * MV.perYard
    if MV.sin then east, north = east * MV.cos - north * MV.sin, east * MV.sin + north * MV.cos end
    return east, north
end
function MV.Inside(east, north)
    local limit = MV.limit
    if MV.round then return east * east + north * north <= limit * limit end
    return math.abs(east) <= limit and math.abs(north) <= limit
end
function MV.Place(pin, x, y)
    pin:ClearAllPoints()
    pin:SetPoint("CENTER", Minimap, "CENTER", x, y)
end
function MV.Lead(pin, x, y, tx, ty, onQuest) ShowLead(pin, Minimap, "CENTER", x, y, tx, ty, 1, onQuest) end
MV.opt = { size = PIN_SIZE, inside = MV.Inside, wasMoved = miniMoved, up = 1, ring = SPOT.RING, count = SPOT.COUNT, countHalf = SPOT.COUNT_HALF }

local function LayoutMiniPins()
    miniUsed = 0
    if not db or not db.minimap or #nearby == 0 or not Minimap:IsVisible() or not Arrange then
        HideMiniPins(1)
        return
    end
    local instance, px, py = PlayerWorldPos()
    if not instance then HideMiniPins(1); return end

    local width = Minimap:GetWidth()
    local radius = width / 2
    MV.px, MV.py = px, py
    MV.perYard = width / MinimapDiameter()
    MV.round = not (GetMinimapShape and GetMinimapShape() ~= "ROUND")
    MV.limit = radius - PIN_SIZE / 2
    MV.sin, MV.cos = nil, nil
    if GetCVar("rotateMinimap") == "1" then
        local facing = GetPlayerFacing and GetPlayerFacing()
        if not facing or IsSecret(facing) then HideMiniPins(1); return end
        -- The minimap turns so the way you face is up.
        MV.sin, MV.cos = math.sin(-facing), math.cos(-facing)
    end

    -- what to keep clear: the quest markers
    local no = 0
    for _, m in ipairs(questNear) do
        local east, north = MV.ToMini(m.wx, m.wy)
        if east * east + north * north <= radius * radius * 2 then
            no = no + 1
            SPOT.Mark(Slot(miniObstacles, no), east, north, m.kind)
        end
    end
    for i = #miniObstacles, no + 1, -1 do miniObstacles[i] = nil end

    local ni = 0
    for _, item in ipairs(nearby) do
        local east, north = MV.ToMini(item.wx, item.wy)
        if MV.Inside(east, north) then
            ni = ni + 1
            local it = Slot(miniItems, ni)
            it.npc, it.cat, it.key, it.x, it.y, it.mark = item.npc, item.cat, item.npc.id or item.npc.name, east, north, nil
            it.near = (east * east + north * north) < (SPOT.NEAR_YARDS * MV.perYard) ^ 2
            it.kin = item.cat.keep and item.cat.key or nil
        end
    end
    for i = #miniItems, ni + 1, -1 do miniItems[i] = nil end
    if ni == 0 then HideMiniPins(1); return end

    local groups, n = Arrange(miniItems, miniObstacles, MV.opt)
    miniUsed = DrawGroups(miniItems, miniObstacles, groups, n, GetMiniPin, MV.Place, MV.Lead, miniMoved,
        nil, ArrowFade, GLIDE)
    HideMiniPins(miniUsed + 1)
end

local miniDriver, miniLayoutIn = CreateFrame("Frame"), 0
miniDriver:SetScript("OnUpdate", function(_, elapsed)
    rebuildIn = rebuildIn - elapsed
    if rebuildIn <= 0 then
        rebuildIn = 1          -- filters, zone and newly learned NPCs show up within a second
        NPCGo.CheckNews()
        RebuildNearby()
    end
    -- 30 times a second is smooth on the minimap and far lighter than every frame
    -- (every frame left megabytes of garbage: user's memory readout, Nov 24).
    miniLayoutIn = miniLayoutIn - elapsed
    if miniLayoutIn > 0 then return end
    miniLayoutIn = 0.033
    LayoutMiniPins()
end)
miniDriver:RegisterEvent("ZONE_CHANGED_NEW_AREA")
miniDriver:RegisterEvent("PLAYER_ENTERING_WORLD")
miniDriver:SetScript("OnEvent", function() rebuildIn = 0; miniLayoutIn = 0 end)


-- ==========================================
-- SLASH COMMANDS
-- ==========================================

SLASH_AETHERPATHFINDER1 = "/pfm"
SLASH_AETHERPATHFINDER2 = "/aetherpathfinder"

SlashCmdList["AETHERPATHFINDER"] = function(msg)
    local command = (msg:match("^(%S*)") or ""):lower()
    local prefix = "|cff4da6ffAetherPathfinder:|r "
    if not db then return end

    if command == "find" then
        -- /pfm find [words]: the Find an NPC window (AetherPathfinder_Find.lua)
        if AetherPathfinder_Find then AetherPathfinder_Find(msg:match("^%S+%s+(.+)$")) end
        return
    elseif command == "stats" then
        local maps, total = 0, 0
        for _, list in pairs(db.npcs) do
            maps = maps + 1
            for _ in pairs(list) do total = total + 1 end
        end
        local seedTotal, seedMaps = 0, 0
        for _, list in pairs(AetherPathfinder_Seed or {}) do
            seedMaps = seedMaps + 1
            seedTotal = seedTotal + #list
        end
        print(prefix .. total .. " NPCs learned across " .. maps .. " maps, plus "
            .. seedTotal .. " built-in locations across " .. seedMaps .. " maps"
            .. (db.useSeed and "." or " (turned off)."))
        local info = AetherPathfinder_SeedInfo or {}
        if info.source == "downloaded" then
            print(prefix .. "Built-in data: downloaded from QuestieDB, " .. tostring(info.version) .. ".")
        else
            print(prefix .. "Built-in data: the copy bundled with the addon"
                .. (info.problem and (" (download couldn't be used: " .. info.problem .. ")") or "")
                .. ". To keep it up to date automatically, run the setup command in AetherAddons-README.txt.")
        end
    elseif command == "debug" then
        -- Report what the world map is doing, to track down missing markers.
        if not mapReady then
            print(prefix .. "the world map hasn't loaded yet. Open it once (M), then try again.")
            return
        end
        local mapID = mapFrame:GetMapID()
        local info = mapID and C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
        print(prefix .. "map " .. tostring(mapID) .. " (" .. tostring(info and info.name) .. ")"
            .. ", you are " .. tostring(UnitFactionGroup("player"))
            .. ", class filters follow " .. ClassName(SelectedClass()))
        local seed = AetherPathfinder_Seed and AetherPathfinder_Seed[mapID]
        local learned = db.npcs[mapID]
        local learnedCount = 0
        for _ in pairs(learned or {}) do learnedCount = learnedCount + 1 end
        local listed, withFilter = 0, 0
        ForEachOnMap(mapID, function(npc)
            listed = listed + 1
            if MainCategory(npc) then withFilter = withFilter + 1 end
        end)
        print(prefix .. "built-in for this map: " .. (seed and #seed or 0)
            .. (db.useSeed and "" or " (turned off)") .. ", learned: " .. learnedCount
            .. ", your faction's: " .. listed .. ", with a filter turned on: " .. withFilter)
        local shown, sampleLevel = 0, nil
        for i = 1, usedPins do
            if pins[i]:IsShown() then shown = shown + 1; sampleLevel = sampleLevel or pins[i]:GetFrameLevel() end
        end
        local topOther = 0
        for _, child in ipairs({ canvas:GetChildren() }) do
            if not child.isAetherPin then topOther = math.max(topOther, child:GetFrameLevel() or 0) end
        end
        print(prefix .. string.format("markers drawn: %d, marker level: %s, highest other map layer: %d, "
            .. "map size: %.0f x %.0f, zoom: %.2f", shown, tostring(sampleLevel), topOther,
            canvas:GetWidth(), canvas:GetHeight(), GetCanvasScale()))
        if shown > 0 then
            local p1 = pins[1]
            print(prefix .. string.format("first marker: %s at %.1f, %.1f",
                tostring(p1.npc and p1.npc.name), (p1.npc and p1.npc.x or 0) * 100, (p1.npc and p1.npc.y or 0) * 100))
        end
    elseif command == "flights" then
        local st = lastFlightSync
        local count = 0
        for _ in pairs(KnownFlights()) do count = count + 1 end
        print(prefix .. count .. " flight masters marked discovered on this character.")
        print(prefix .. string.format("last flight map: %d known paths listed (%s, map %s), "
            .. "%d placed on the map, %d matched to a flight master.",
            st.listed, st.method, tostring(st.mapID), st.placed, st.matched))
        local t = st.talk
        if t then
            print(prefix .. string.format("flight master you talked to: id %s (readable: %s), your position: %s, "
                .. "nearest marker: %s (id %s) %.0f yards away, ids match: %s.",
                tostring(t.id), tostring(t.guidReadable), t.havePos and "yes" or "no",
                tostring(t.nearest), tostring(t.nearestID), t.nearestYards or -1, tostring(t.idMatches)))
        else
            print(prefix .. "no flight master talked to since the last /reload.")
        end
    elseif command == "clearzone" then
        local mapID = C_Map.GetBestMapForUnit("player")
        if mapID then
            db.npcs[mapID] = nil
            if db.mailboxes then db.mailboxes[mapID] = nil end
            pinsDirty = true
            print(prefix .. "Forgot every NPC in this zone.")
        end
    elseif command == "defaults" then
        -- options and NPC types back to how they started; learned NPCs are kept
        for k, v in pairs(OPTION_DEFAULTS) do db[k] = v end
        db.filters = db.filters or {}
        for _, cat in ipairs(CATEGORIES) do db.filters[cat.key] = cat.on and true or false end
        -- this character: types that follow your class back on Auto
        local mine = Mine()
        if mine then
            for k in pairs(mine) do mine[k] = nil end
            for _, cat in ipairs(CATEGORIES) do
                if not AUTO_KEYS[cat.key] then mine[cat.key] = cat.on and true or false end
            end
        end
        db.allTypes = nil
        pinsDirty = true; rebuildIn = 0
        print(prefix .. "settings back to their defaults (learned NPCs kept).")
    elseif command == "reset" then
        db.npcs = {}
        db.mailboxes = {}
        pinsDirty = true
        print(prefix .. "Forgot every NPC.")
    else
        print(prefix .. "/pfm stats, /pfm debug, /pfm flights, /pfm clearzone, /pfm reset. Use the NPCs button on the world map to filter.")
    end
end

-- ==========================================
-- FOR AETHERHUB
-- ==========================================

AetherPathfinder_API = {
    classes        = (function()
        local list = {}
        for _, c in ipairs(CLASS_LIST) do list[#list + 1] = c.token end
        return list
    end)(),
    ClassName      = ClassName,
    SelectedClass  = SelectedClass,
    HasClassPet    = HasClassPet,
    GetClassChoice = ClassChoice,
    -- This character's NPC types (Your Character in AetherHub): Shown / Set,
    -- and whether each follows Auto (your class and professions).
    CATEGORIES     = (function()
        local list = {}
        for _, cat in ipairs(CATEGORIES) do list[#list + 1] = { key = cat.key, label = cat.label, auto = AUTO_KEYS[cat.key] or false } end
        return list
    end)(),
    Shown          = Shown,
    SetShown       = SetShown,
    IsAuto         = IsAuto,
    SetAuto        = SetAuto,
    AutoOn         = AutoOn,
    -- After the Hub copied a setup or restored its defaults: the types that
    -- don't follow your class take the new shared choices; the rest stay.
    UseFilters     = function()
        local mine = Mine()
        if not mine then return end
        for _, cat in ipairs(CATEGORIES) do
            if not AUTO_KEYS[cat.key] and db.filters[cat.key] ~= nil then mine[cat.key] = db.filters[cat.key] and true or false end
        end
        pinsDirty = true
    end,
    Fits           = Fits,
    AllTypes       = function() return db and db.allTypes and true or false end,
    SetAllTypes    = function(v) if db then db.allTypes = v and true or nil; pinsDirty = true end end,
    ForgetKnown    = function() ForgetKnown(); pinsDirty = true end,
    LearnPool      = LearnPool,
    OverTheWorld   = function(tip) return AetherPathfinder_OverTheWorld(tip) end,
    LoadData       = function() return LoadData() end,
    FishZoneState  = function(zone, skill) return FishZoneState(zone, skill) end,
    SetClassChoice = SetClassChoice,
    LabelFor       = function(key) return CATEGORY_BY_KEY[key] and LabelFor(CATEGORY_BY_KEY[key]) or key end,
    Refresh        = function() pinsDirty = true; rebuildIn = 0 end,
    -- Every NPC shown on a map, including ones learned on its village/zone level.
    ForEachOnMap   = function(mapID, fn) if db then ForEachOnMap(mapID, fn) end end,
    -- For Find an NPC (AetherPathfinder_Find.lua): every NPC you could go
    -- to, map by map (your faction; mailboxes too, no fishing spots).
    ForEachFindable = function(fn)
        if not db then return end
        local maps = AllMapIDs()
        for mapID in pairs(AetherPathfinder_Mailboxes or {}) do maps[mapID] = true end
        for mapID in pairs(db.mailboxes or {}) do maps[mapID] = true end
        for mapID in pairs(maps) do
            ForEachNPC(mapID, function(npc) if npc.x then fn(npc, mapID) end end, { find = true })
        end
    end,
    -- Its main type (a CATEGORIES entry, with the key your class resolves it
    -- to), every type it has, an icon pin like the map's, and how to go there.
    MainCategory   = function(npc) return MainCategory(npc, true) end,
    KeysOf         = function(npc)
        local keys = {}
        for stored in pairs(npc.cats or {}) do
            local k = ResolveKey(npc, stored)
            if k then keys[k] = true end
        end
        return keys
    end,
    CategoryWords  = function(key) local c = CATEGORY_BY_KEY[key]; return c and c.words, c and LabelFor(c) end,
    MakeIcon       = function(parent, npc)
        local pin = MakePin(parent)
        pin.plain = true                     -- a list's icon: no glow
        pin:SetScript("OnEnter", nil); pin:SetScript("OnLeave", nil)
        if pin.EnableMouse then pin:EnableMouse(false) end
        local cat = npc and MainCategory(npc, true)
        if cat then Paint(pin, cat, npc) end
        return pin
    end,
    PaintIcon      = function(pin, npc) local cat = npc and MainCategory(npc, true); if cat then Paint(pin, cat, npc) end end,
    GoTo           = function(npc, mapID) return NPCGo.Go(npc, mapID) end,
    MarkAt         = function(npc, mapID) return NPCGo.Mark(npc, mapID) end,
    CanDirect      = function() return NPCGo.CanDirect() end,
    Button         = function(parent, name, small) return AetherButton(parent, name, small) end,
    _PinClick      = function(pin, button) NPCGo.PinClick(pin, button) end,     -- for tests
    _PinTooltip    = function(pin) ShowPinTooltip(pin) end,                     -- for tests

    -- For AetherLedger's travel directions. Positions are 0 to 1 on mapID.
    -- Flight masters your faction can use, with known = true for paths this character has.
    FlightMasters  = function()
        local list, seen = {}, {}
        if not db then return list end
        local mine = MyFactionCode()
        for mapID in pairs(AllMapIDs()) do
            ForEachNPC(mapID, function(npc)
                if npc.cats and npc.cats.flight and npc.id and npc.x and not seen[npc.id]
                        and (not npc.faction or npc.faction == 3 or npc.faction == mine) then
                    seen[npc.id] = true
                    list[#list + 1] = { id = npc.id, name = npc.name, map = mapID, x = npc.x, y = npc.y,
                                        known = KnownFlights()[npc.id] == true }
                end
            end)
        end
        return list
    end,
    -- Trainers whose title has one of words (and, if given, one of titleWords).
    Trainers       = function(words, titleWords)
        local list, seen = {}, {}
        if not db then return list end
        local mine = MyFactionCode()
        local function Has(text, set)
            for _, w in ipairs(set) do if text:find(w, 1, true) then return true end end
            return false
        end
        for mapID in pairs(AllMapIDs()) do
            ForEachNPC(mapID, function(npc)
                local sub = npc.sub and npc.sub:lower()
                if sub and npc.x and not seen[npc.id or npc] and Has(sub, words)
                        and ((npc.cats and npc.cats.prof and not sub:find("suppl", 1, true)) or sub:find("trainer", 1, true))
                        and (not titleWords or Has(sub, titleWords))
                        and (not npc.faction or npc.faction == 3 or npc.faction == mine) then
                    seen[npc.id or npc] = true
                    list[#list + 1] = { name = npc.name, sub = npc.sub, map = mapID, x = npc.x, y = npc.y }
                end
            end)
        end
        return list
    end,
}
