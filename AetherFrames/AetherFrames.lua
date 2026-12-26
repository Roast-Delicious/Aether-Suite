-- AetherFrames: player, pet, target and party frames in the Aether look.
-- A round portrait crest (blue ring, gold ring; a mob's ring in its level color, with a skull and crossbones for elites, rares and bosses) with a capsule
-- of bars that slides out from behind it; the capsule, bars and gold name line
-- are notched to follow the ring. Frames fade out of combat (text and faces
-- stay solid), and work like Blizzard's: click to target, right-click menu.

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

local ADDON = ...
local PREFIX = "|cff4da6ffAetherFrames:|r "
local function Print(msg) print(PREFIX .. msg) end

local defaults = {
    enabled     = true,   -- replace Blizzard's player, pet and target frames
    buffs       = true,   -- the target's buffs and debuffs under its frame
    mobBadge    = true,   -- your target: a badge for how it feels about you, its name colored by why it matters (Dec 26)
    myBuffs     = false,  -- your own buffs in your frame (Blizzard shows them top right)
    scale       = 1,
    locked      = true,
    threat      = true,   -- threat on the rim (you, your pet, party) and the target's gem (Dec 21)
    party       = true,   -- party frames in the Aether look (Blizzard's hidden; reload)
    tot         = true,   -- target of target, under the target frame (reload)
    portrait3d  = true,   -- live 3D portraits on storm clouds (off: the game's flat ones)
    hitGlow     = true,   -- a quick red flash around a crest when that unit is hit (not the target)
    hitNumbers  = false,  -- the damage, floating up over the portrait
    levelGlow   = true,   -- an enemy mob as your target: its portrait glow in its level color
    petStorm    = true,   -- storm wings and a dark halo in your pet's portrait when it dies (Dec 24)
    classGlow   = true,   -- players and friendly NPCs (target, target of target, party): class color
    castStrip   = true,   -- a flame over your frame and your target's while casting (Blizzard's cast bar hidden; reload)
    pvp         = true,   -- the minimap's flame swords by your crest while you're PvP flagged (time left in front), and on a flagged player you target
}

local db
local frames = {}
local inCombat = false

local BLUE   = { 0.30, 0.70, 1.00 }
local GOLD   = { 1.00, 0.69, 0.00 }
local DARK   = { 0.043, 0.051, 0.071 }   -- inside the rings
local PANEL  = { 0.051, 0.051, 0.051 }   -- capsule fill (AetherMeter's window color)
local BARBG  = { 0.024, 0.039, 0.071 }
-- Threat (Dec 21): its constants and helpers live in one table (THR), so the
-- file stays under Lua's 200 top-level locals (WoW's limit too).
local THR = {}
THR.AMBER = { 1.00, 0.50, 0.12 }   -- threat: getting close / about to pull
-- The threat ring (user Dec 21 13:45-13:55, B of mock/threat_outer_ring.py with
-- the water and flames of mock/threat_ring_fx.py): on your crest, your pet's and
-- your party's the face fills out to RING_IN of the radius and the ring outside
-- it shows the threat state. Art: tools/gen_threat_ring.py (4 x 4 flipbooks).
THR.RING_IN = 0.80          -- the face's edge, of the crest's radius (the ring is the rest; user 14:15 "widen the ring just a bit")
THR.MEDAL_AT = 0.90         -- the medallions' centres: the ring's middle, of the radius (Dec 22 14:47)
THR.OUTLINE = { 72 / 255, 128 / 255, 179 / 255 }   -- the frames' outline: the water ring's highlight blue (Dec 22 14:29; was BLUE)
THR.SPILL = 1.25            -- the ring art's box, of the crest's size: the flame tips run past the rim
THR.WATER_LOOP, THR.AMBER_LOOP, THR.FIRE_LOOP = 5.3, 2.4, 1.6
THR.RED   = { 0.92, 0.20, 0.18 }   -- threat: it's on you
local HIT    = { 1.00, 0.16, 0.10 }      -- the hit flash and damage numbers    -- the Aether title strips; the portrait glow's edge
local CIRCLE = "Interface\\CHARACTERFRAME\\TempPortraitAlphaMask"

local function IsSecret(v) return issecretvalue ~= nil and issecretvalue(v) end

-- ==========================================
-- FONTS
-- ==========================================
local function MakeFont(name, size, outline)
    local f = CreateFont(name)
    local file = (GameFontNormal and GameFontNormal:GetFont()) or "Fonts\\FRIZQT__.TTF"
    f:SetFont(file, size, outline and "OUTLINE" or "")
    f:SetShadowColor(0, 0, 0, 1)
    f:SetShadowOffset(1, -1)
    return f
end
-- Names and levels: Fira Sans Bold (SIL Open Font License, see
-- Media\\FiraSans-OFL.txt), heavier than WoW's font so they stand out.
-- If it can't load, WoW's own font is kept.
local NAME_FILE = "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-Bold.ttf"
local function NameFont(name, size)
    local f = MakeFont(name, size, true)
    local ok, set = pcall(f.SetFont, f, NAME_FILE, size, "OUTLINE")
    if not ok or set == false then
        f:SetFont((GameFontNormal and GameFontNormal:GetFont()) or "Fonts\\FRIZQT__.TTF", size, "")
    end
    return f
end
local NAME_FONT     = NameFont("AetherFramesNameFont", 12)
local NAME_FONT_SM  = NameFont("AetherFramesNameSmallFont", 11)
-- Level badges: white numbers with a black outline, readable on every
-- badge color (red and orange included).
local function BadgeFont(name, size)
    local f = MakeFont(name, size, true)
    f:SetShadowOffset(0, 0)
    pcall(f.SetFont, f, NAME_FILE, size, "OUTLINE")
    return f
end
local BADGE_FONT    = BadgeFont("AetherFramesBadgeFont", 11)
local BADGE_FONT_SM = BadgeFont("AetherFramesBadgeSmallFont", 9)
local HIT_FONT      = BadgeFont("AetherFramesHitFont", 14)       -- damage numbers (crits bigger)
local HIT_FONT_SM   = BadgeFont("AetherFramesHitSmallFont", 12)
local PVP_FONT      = BadgeFont("AetherFramesPvPFont", 14)        -- the PvP time in front of the swords
local HIT_FONT_CRIT = BadgeFont("AetherFramesHitCritFont", 18)
local NUM_FONT      = MakeFont("AetherFramesNumberFont", 11, true)
local TIMER_FONT    = MakeFont("AetherFramesTimerFont", 10, true)

-- ==========================================
-- SHAPES (all in frame units, measured from the frame's ring side)
-- ==========================================
-- Each frame is laid out as if the ring were on the left; the target frame
-- mirrors every x. Textures that fade are kept in f.soft with their own alpha.

local function Tex(f, layer, sub, color, a, soft)
    local t = f:CreateTexture(nil, layer, nil, sub)
    t:SetColorTexture(color[1], color[2], color[3], 1)
    t.baseAlpha = a or 1
    t:SetAlpha(t.baseAlpha)
    if soft then f.soft[#f.soft + 1] = t end
    return t
end

-- Place a texture by its left edge x (from the ring side), top y and size.
local function Place(f, t, x, y, w, h)
    t:ClearAllPoints()
    if f.mirror then
        t:SetPoint("TOPRIGHT", f, "TOPRIGHT", -x, -y)
    else
        t:SetPoint("TOPLEFT", f, "TOPLEFT", x, -y)
    end
    t:SetSize(math.max(0.01, w), math.max(0.01, h))
end

-- Smooth, pre-drawn shapes (Media\*.tga: white with soft edges, tinted here).
-- Pixel snapping is off so they stay smooth at any scale. `flip` mirrors
-- the image on the target frame.
local ART = "Interface\\AddOns\\AetherHub\\Media\\"
local function Art(f, layer, sub, file, color, a, soft, x, y, w, h, flip)
    local t = f:CreateTexture(nil, layer, nil, sub)
    t:SetTexture(ART .. file)
    t:SetVertexColor(color[1], color[2], color[3], 1)
    if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false) end
    if t.SetTexelSnappingBias then t:SetTexelSnappingBias(0) end
    if flip and f.mirror then t:SetTexCoord(1, 0, 0, 1) end
    t.baseAlpha = a or 1
    t:SetAlpha(t.baseAlpha)
    if soft then f.soft[#f.soft + 1] = t end
    Place(f, t, x, y, w, h)
    return t
end

-- Center a texture at (x, y) from the ring side / top.
local function PlaceCenter(f, t, x, y)
    t:ClearAllPoints()
    t:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - x) or x, -y)
end



-- A mob's mark: a skull and crossbones centered on top of its crest (user,
-- Dec 23 08:47-10:38; mockups mock/skull_marks.py and mock/skull_pulse.py,
-- art from tools/gen_unit_marks.py). Elite: a bone skull, gold bones, ember
-- eyes. Rare: a pale ghost with blue eyes and a blood star on its brow,
-- which heats up until it burns and cools again (THR.StarGlow). Rare elite:
-- the same with gold bones. Boss: horns and red eyes. SIZE and UP (how far
-- its middle sits above the crest's) are of the crest's size. (Until 1.28.2:
-- gold wings, a feather, and a crown.)
THR.MARK = {
    elite = { "mark_elite", 0.685, 0.546 },
    rare = { "mark_rare", 0.685, 0.546 },
    rareelite = { "mark_rareelite", 0.685, 0.546 },
    worldboss = { "mark_boss", 0.75, 0.577 },
    glow = { "mark_rareglow", 0.685, 0.546 },
}
THR.MARKED = { "target", "targettarget" }
THR.STAR_LOOP = 3           -- seconds from blood to burning and back ("slow burn")
-- Class glyphs (original Aether designs), by the game's class tokens.
local CLASS_GLYPH = {
    HUNTER = "hunter", MAGE = "mage", WARRIOR = "warrior", ROGUE = "rogue", PRIEST = "priest",
    PALADIN = "paladin", DRUID = "druid", SHAMAN = "shaman", WARLOCK = "warlock",
}

local function Circle(cx, R, dy)
    if math.abs(dy) >= R then return cx end
    return cx + math.sqrt(R * R - dy * dy)
end

-- Point a 3D portrait's camera at the face (pulled back a little on the pet,
-- so more of the glow shows around it).
-- /af portraits zoom|shift tune these live (db.portraitTune, by group: all,
-- player, pet, target, tot, party; a group's own value beats "all").
local CAM = { pet = 1.25 }
local function TuneGroup(unit)
    if unit == "targettarget" then return "tot" end
    if type(unit) == "string" and unit:match("^party%d$") then return "party" end
    return unit
end
local function Tune(unit, k)
    local t = AetherFramesDB and AetherFramesDB.portraitTune
    if not t then return nil end
    local g = t[TuneGroup(unit)]
    if g and g[k] ~= nil then return g[k] end
    return t.all and t.all[k]
end
-- Players (you, and a player in the target, target of target or party
-- frames) all get exactly your portrait's camera, so a character looks the
-- same size everywhere (user, Dec 6: the target's was bigger and cut off at
-- the bottom), pulled back a little and raised so the shoulders sit inside
-- the ring. Mobs and NPCs keep their own framing.
-- Your pet gets its own frame's camera and pose everywhere too (user's clip,
-- Dec 24 03:09: the target of target showed Johnson at the tot zoom, 1.3,
-- without his Walk pose, and he flew out of the circle).
local PLAYER_PULLBACK, PLAYER_RAISE = 1.12, 2
function THR.IsMyPet(unit)
    if unit == "pet" then return true end
    if unit == "player" then return false end
    local ok, same = pcall(UnitIsUnit, unit, "pet")
    if ok and not IsSecret(same) then return same and true or false end
    local okA, a = pcall(UnitGUID, unit)            -- hidden: compare the ids
    local okB, b = pcall(UnitGUID, "pet")
    if not (okA and okB) or IsSecret(a) or IsSecret(b) then return false end
    return a ~= nil and a == b
end
local function CameraGroup(unit)
    if unit == "player" then return "player" end
    if THR.IsMyPet(unit) then return "pet" end
    if UnitIsPlayer and UnitExists and UnitExists(unit) then
        local ok, isPlayer = pcall(UnitIsPlayer, unit)
        if ok and isPlayer == true then return "player" end
    end
    return unit
end
-- A portrait's pose (user Dec 16 06:46-07:02: Johnson's flying idle loop
-- takes him out of the circle). /af portraits pose [who] next|prev|<id>|off
-- tries the animations the model has; the pick is kept in
-- AetherFramesDB.portraitPose[group] and played whenever the model loads.
-- Pets' poses are kept per pet, by name (user Dec 16 07:10: "Not sure how
-- it will look with other pets"): portraitPose.pets[name]. A pose saved for
-- "pet" before that goes to the pet out the first time it's read.
local Pose = {}
function Pose.PetName()
    local n = UnitName and UnitName("pet")
    if n == nil or (issecretvalue and issecretvalue(n)) or n == "" then return nil end
    return n
end
function Pose.Of(unit)
    local t = AetherFramesDB and AetherFramesDB.portraitPose
    if not t then return nil end
    local g = TuneGroup(unit)
    if g ~= "pet" and not THR.IsMyPet(unit) then return t[g] end
    local name = Pose.PetName()
    if not name then return nil end
    t.pets = t.pets or {}
    if t.pet then                                   -- the old one-for-all-pets pick
        if t.pets[name] == nil then t.pets[name] = t.pet end
        t.pet = nil
    end
    return t.pets[name]
end
function Pose.Set(unit, id)
    AetherFramesDB = AetherFramesDB or {}
    local t = AetherFramesDB.portraitPose or {}
    AetherFramesDB.portraitPose = t
    if id == 0 then id = nil end
    local g = TuneGroup(unit)
    if g == "pet" then
        local name = Pose.PetName()
        if not name then return end
        t.pets = t.pets or {}
        t.pets[name] = id
        t.pet = nil
    else
        t[g] = id
    end
end
function Pose.Apply(m, unit)
    local id = Pose.Of(unit)
    if not (id and m.SetAnimation) then return end
    if m.HasAnimation then
        local ok, has = pcall(m.HasAnimation, m, id)
        if ok and has == false then return end
    end
    pcall(m.SetAnimation, m, id)
end
-- the animations this model has (ids 0-1500)
function Pose.List(m)
    local list = {}
    if not (m and m.HasAnimation) then return list end
    for id = 0, 1500 do
        local ok, has = pcall(m.HasAnimation, m, id)
        if ok and has then list[#list + 1] = id end
    end
    return list
end
-- names for the common ones (the game's animation list)
Pose.NAMES = { [0] = "Stand", [1] = "Death", [2] = "Spell", [3] = "Stop", [4] = "Walk", [5] = "Run", [6] = "Dead",
    [7] = "Rise", [8] = "Stand (wounded)", [9] = "Combat (wounded)", [10] = "Combat (critical)", [11] = "Shuffle left",
    [12] = "Shuffle right", [13] = "Walk backwards", [14] = "Stunned", [16] = "Attack", [17] = "Attack", [20] = "Parry",
    [25] = "Ready (battle stance)", [26] = "Ready", [30] = "Dodge", [31] = "Spell (precast)", [32] = "Spell (cast)",
    [37] = "Jump (start)", [38] = "Jump", [39] = "Jump (end)", [40] = "Fall", [41] = "Swim (idle)", [42] = "Swim",
    [50] = "Loot", [55] = "Battle roar", [60] = "Talk", [61] = "Eat", [64] = "Talk (exclaim)", [66] = "Bow",
    [67] = "Wave", [68] = "Cheer", [69] = "Dance", [70] = "Laugh", [71] = "Sleep", [72] = "Sit", [73] = "Rude",
    [74] = "Roar", [75] = "Kneel" }

local function FitCamera(m, unit)
    local u = CameraGroup(unit)
    local isCharacter = (u == "player")
    pcall(m.SetPortraitZoom, m, 1)
    local zoom = Tune(u, "zoom") or CAM[u] or 1
    if isCharacter then zoom = zoom * PLAYER_PULLBACK end
    if m.SetCamDistanceScale then pcall(m.SetCamDistanceScale, m, zoom) end
    local x, y = Tune(u, "x") or 0, (Tune(u, "y") or 0) + (isCharacter and PLAYER_RAISE or 0)
    if m.SetViewTranslation then pcall(m.SetViewTranslation, m, x, y) end
    Pose.Apply(m, unit)
end

-- ==========================================
-- STORM CLOUDS AND THE PET'S STORM
-- ==========================================
-- User, Dec 24 06:54-07:01 ("I really like the background behind the storm
-- wings"): drifting storm clouds behind every portrait, in the color the glow
-- had (level, class, Aether blue; TintGlow); a flat portrait gets them still.
-- And when your pet dies, 2B of mock/dead_wings.py takes its model's place:
-- gray wings under an eclipse halo, with lightning. Only the pet's death does
-- it; its own pose and camera aren't touched. Art: tools/gen_storm_art.py.
THR.STORMY = { pet = true, target = true, targettarget = true }      -- where your pet can show
THR.STORM = {
    beat = 3.6,                                          -- seconds for one beat of the wings
    swap = 0.8,                                          -- the flash that trades model and storm
    bolt = 4.3,                                          -- seconds between lightning strikes
    sky = { lo = { 0.078, 0.10, 0.14 }, hi = { 0.55, 0.63, 0.70 } },   -- storm gray: the dark sky, the clouds
}
-- The two cloud layers over a dark disc, all inside the face's circle.
function THR.CloudSky(f, back)
    local function Tex(sub, file, wrap)
        local t = back:CreateTexture(nil, "ARTWORK", nil, sub)
        if wrap then t:SetTexture(file, "REPEAT", "CLAMP") else t:SetTexture(file) end
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        t:SetAllPoints(back)
        return t
    end
    f.portraitDisc = Tex(1, CIRCLE)
    f.clouds = { Tex(2, ART .. "storm_cloud", true), Tex(3, ART .. "storm_cloud", true) }
    if back.CreateMaskTexture then
        local mask = back:CreateMaskTexture()
        mask:SetTexture(ART .. "storm_mask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
        mask:SetAllPoints(back)
        for _, t in ipairs(f.clouds) do if t.AddMaskTexture then t:AddMaskTexture(mask) end end
    end
    THR.cloudN = (THR.cloudN or 0) + 1
    f.cloudAt = (THR.cloudN * 0.37) % 1                  -- no two portraits show the same sky
    THR.DriftClouds(f, 0)
end
-- The clouds at a time: the art repeats sideways, a face shows half of it;
-- the second layer is upside down and faster. Offsets stay in 0..1.
function THR.DriftClouds(f, clock)
    local a = (f.cloudAt + clock * 0.025) % 1
    local b = (f.cloudAt * 2 + clock * 0.047) % 1
    f.clouds[1]:SetTexCoord(a, a + 0.5, 0, 1)
    f.clouds[2]:SetTexCoord(b, b + 0.5, 1, 0)
end
function THR.TintSky(f, lo, hi)
    f.portraitDisc:SetVertexColor(lo[1], lo[2], lo[3], 1)
    f.clouds[1]:SetVertexColor(hi[1], hi[2], hi[3], 1)
    f.clouds[2]:SetVertexColor(hi[1], hi[2], hi[3], 0.55)
end
-- The storm over a dead pet: every piece fills the face's square.
function THR.BuildStorm(f, size, cx, cy)
    local st = CreateFrame("Frame", nil, f)
    st:SetFrameStrata("BACKGROUND")
    st:SetFrameLevel(f:GetFrameLevel())                  -- over the model, under the rings (LOW)
    st:SetSize(size, size)
    st:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - cx) or cx, -cy)
    st:EnableMouse(false)
    local function Piece(sub, file, add)
        local t = st:CreateTexture(nil, "ARTWORK", nil, sub)
        t:SetTexture(file == CIRCLE and file or (ART .. file), "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
        if add then t:SetBlendMode("ADD") end
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        t:SetAllPoints(st)
        return t
    end
    st.light = Piece(0, "storm_glow", true); st.light:SetVertexColor(0.51, 0.65, 0.76, 0.55)
    st.bolt = Piece(1, "storm_glow", true); st.bolt:SetVertexColor(0.75, 0.85, 1, 0)
    st.corona = { Piece(2, "storm_corona_1", true), Piece(2, "storm_corona_2", true) }
    st.halo = Piece(3, "storm_halo")
    st.wings = Piece(4, "storm_wings")
    st.flash = Piece(5, CIRCLE); st.flash:SetVertexColor(0.80, 0.88, 0.96, 0)
    st:Hide()
    f.storm = st
end
-- How bright the lightning is, 0 to 1: a strike and its echo.
function THR.Bolt(clock)
    local q = clock % THR.STORM.bolt
    if q >= 1 then return 0 end
    return math.max(math.exp(-q * 9), q > 0.22 and 0.8 * math.exp(-(q - 0.22) * 10) or 0)
end
function THR.PaintStorm(f, clock)
    local st = f.storm
    local n = math.floor((clock / THR.STORM.beat % 1) * 100)          -- 10 x 10 cells of 102 px in 1024
    if st.cell ~= n then
        st.cell = n
        local x, y = (n % 10) * 102, math.floor(n / 10) * 102
        st.wings:SetTexCoord((x + 0.5) / 1024, (x + 101.5) / 1024, (y + 0.5) / 1024, (y + 101.5) / 1024)
    end
    local bolt = THR.Bolt(clock + 1.5)
    st.bolt:SetAlpha(bolt)
    local w = 0.82 + 0.18 * bolt
    st.wings:SetVertexColor(w, w, w, 1)
    local d = 0.011 * math.sin(clock * 2 * math.pi / THR.STORM.beat)  -- the halo floats a little
    st.halo:SetTexCoord(0, 1, -d, 1 - d)
    local k = 0.5 + 0.5 * math.sin(clock * 1.3)
    for i, t in ipairs(st.corona) do
        t:SetTexCoord(0, 1, -d, 1 - d)
        t:SetAlpha((i == 1 and k or 1 - k) * (0.8 + 0.2 * bolt))
    end
end

-- ==========================================
-- BUILDING A FRAME
-- ==========================================
-- spec: unit, mirror, S (ring size), capW (capsule length from the ring's
-- center), padTop, nameH, bars = { { kind, h, gap, text } }, padBottom,
-- textInset (text start from the ring's center), padRight.
-- The 3D portrait's frames (dark backing, glow, model) sit one strata BELOW
-- the unit frame. A model ignores frame levels inside its strata and draws
-- over every texture there, so in LOW the rim couldn't cover it and the model
-- spilled past the face circle (ears, wings, shoulders; user Dec 21 08:28,
-- since the hole shrank in 1.18.3). From BACKGROUND the rim, rings and badges
-- (LOW) draw over it; windows (MEDIUM) still cover all of it.
local PORTRAIT_STRATA = "BACKGROUND"
local function PortraitStrata(f)
    for _, fr in ipairs({ f.faceBacking, f.portraitBack, f.model, f.storm }) do
        if fr and fr.GetFrameStrata and fr:GetFrameStrata() ~= PORTRAIT_STRATA then fr:SetFrameStrata(PORTRAIT_STRATA) end
    end
end
local function Build(name, spec)
    local f = CreateFrame("Button", name, UIParent, "SecureUnitButtonTemplate")
    -- LOW strata, like Blizzard's own unit frames: windows (MEDIUM) then cover
    -- the whole frame. A 3D model ignores frame levels inside its strata, so
    -- in MEDIUM the portrait's head showed through windows (transmog, Dec 6).
    f:SetFrameStrata("LOW")
    f:SetFrameLevel(f:GetFrameLevel() + 3)   -- room below for the 3D portrait's layers
    f.unit, f.mirror, f.spec = spec.unit, spec.mirror, spec
    f.soft = {}
    local S, R = spec.S, spec.S / 2
    local capH = spec.padTop + spec.nameH
    for _, b in ipairs(spec.bars) do capH = capH + b.gap + b.h end
    capH = capH + spec.padBottom
    f.w = R + spec.capW
    f.h = math.max(S, capH) + 12          -- room for the gems
    f:SetSize(f.w, f.h)
    local cx, cy = R + 6, f.h / 2          -- 6: room for the side gem
    f.w = f.w + 6
    f:SetSize(f.w, f.h)
    f.cx, f.cy, f.R = cx, cy, R

    -- Click to target, right-click for the menu (Blizzard's secure handling).
    f:SetAttribute("unit", spec.unit)
    f:SetAttribute("type1", "target")
    f:SetAttribute("type2", "togglemenu")
    f:RegisterForClicks("AnyUp")
    f:SetScript("OnEnter", function(self)
        if UnitFrame_OnEnter then pcall(UnitFrame_OnEnter, self)
        else GameTooltip_SetDefaultAnchor(GameTooltip, self); GameTooltip:SetUnit(self.unit); GameTooltip:Show() end
    end)
    f:SetScript("OnLeave", function(self)
        if UnitFrame_OnLeave then pcall(UnitFrame_OnLeave, self) else GameTooltip:Hide() end
    end)

    -- Capsule: one smooth image for the fill (cut to the ring's curve, with
    -- a rounded end) and one for its outline.
    local capTop = (f.h - capH) / 2
    local rr = capH / 2
    local xc = cx + spec.capW - rr
    local key = spec.art
    Art(f, "BACKGROUND", 0, "cap_" .. key .. "_fill", PANEL, 0.92, true, cx, capTop, spec.capW, capH, true)
    Art(f, "BORDER", 0, "cap_" .. key .. "_edge", THR.OUTLINE, 1, true, cx, capTop, spec.capW, capH, true)
    -- Where the name line ends on the far side: following the rounded end,
    -- the same clearance as at the ring.
    local function FarX(dy)
        local r = rr - 4
        if math.abs(dy) >= r then return xc end
        return xc + math.sqrt(r * r - dy * dy)
    end

    -- The crest: dark disc, gold ring, portrait (the ring around it: f.tring).
    local inner = S - (S > 60 and 14 or 10)
    f.crestDark = Art(f, "ARTWORK", 0, "crest" .. S .. "_dark", DARK, 1, true, cx - R, cy - R, S, S)
    -- With a 3D portrait: the same disc with a hole for the face, over the model.
    f.crestRim = Art(f, "ARTWORK", 0, "crest" .. S .. "_rim", DARK, 1, true, cx - R, cy - R, S, S)
    f.crestRim:Hide()
    f.crestGold = Art(f, "ARTWORK", 2, "crest" .. S .. "_gold", GOLD, 1, true, cx - inner / 2, cy - inner / 2, inner, inner)
    -- With a 3D portrait the rim's hole sits a unit inside the model's square,
    -- so its corners never show (a ghost's glow, a warlock's pet), and this
    -- gold ring hugs the hole in place of the usual one (user, Dec 15 14:29,
    -- look B in mock/portrait_square_frame.py; art from tools/gen_frame_art.py).
    local g = S / math.sqrt(2) / 2
    f.crestGold3d = Art(f, "ARTWORK", 2, "crest" .. S .. "_gold3d", GOLD, 1, true, cx - g, cy - g, 2 * g, 2 * g)
    f.crestGold3d:Hide()
    -- Threat halo: a soft glow just outside the blue ring in the threat
    -- state's color (Dec 21, option C of mock/threat_rims.py); off when safe.
    local HS = S + 34
    f.threatHalo = Art(f, "BACKGROUND", -8, "halo" .. S, THR.RED, 1, false, cx - HS / 2, cy - HS / 2, HS, HS)
    f.threatHalo:SetAlpha(0)
    -- Hit flash: the same halo in red, over the threat glow, never faded.
    if spec.unit ~= "target" and spec.unit ~= "targettarget" then
        f.hitGlow = Art(f, "BACKGROUND", -7, "halo" .. S, HIT, 1, false, cx - HS / 2, cy - HS / 2, HS, HS)
        f.hitGlow:SetAlpha(0)
        local n = f:CreateFontString(nil, "OVERLAY", nil, 7)
        n:SetFontObject(S > 60 and HIT_FONT or HIT_FONT_SM)
        n:SetTextColor(HIT[1], HIT[2], HIT[3])
        n:SetAlpha(0)
        f.hitNumber, f.hitNumberY = n, cy
    end
    local face = f:CreateTexture(nil, "ARTWORK", nil, 1)
    face:SetSize(inner - 2, inner - 2)
    PlaceCenter(f, face, cx, cy)
    if face.AddMaskTexture and f.CreateMaskTexture then
        local mask = f:CreateMaskTexture()
        -- a soft edge, so the storm clouds show around the flat picture: the
        -- game bakes a dark background into it (user Dec 24 06:56)
        mask:SetTexture(ART .. "storm_facemask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
        mask:SetAllPoints(face)
        face:AddMaskTexture(mask)
    end
    f.face = face
    -- 3D portrait (see SetFace): a glow and the unit's model on two frames just
    -- below this one, so the rings, chevrons and badges draw over the model and
    -- the rim hides its square corners. The model is the largest square that
    -- fits inside the crest.
    -- A solid dark disc behind the face that never fades, so a face faded in
    -- combat sinks into dark instead of showing the ground through it.
    local backing = CreateFrame("Frame", nil, f)
    backing:SetFrameStrata(PORTRAIT_STRATA)
    backing:SetFrameLevel(math.max(0, f:GetFrameLevel() - 3))
    backing:SetSize(inner - 2, inner - 2)
    PlaceCenter(f, backing, cx, cy)
    backing:EnableMouse(false)
    local bt = backing:CreateTexture(nil, "BACKGROUND")
    bt:SetTexture(CIRCLE); bt:SetVertexColor(DARK[1], DARK[2], DARK[3], 1); bt:SetAllPoints(backing)
    f.faceBacking = backing
    local okM, m = pcall(CreateFrame, "PlayerModel", nil, f)
    if okM and m then
        local fd = 2 * R * THR.RING_IN                          -- the glow fills the face: the ring's inside (every crest has the ring, 1.28.0)
        local back = CreateFrame("Frame", nil, f)
        back:SetFrameStrata(PORTRAIT_STRATA)
        back:SetFrameLevel(math.max(0, f:GetFrameLevel() - 2))
        back:SetSize(fd, fd)
        PlaceCenter(f, back, cx, cy)
        back:EnableMouse(false)
        THR.CloudSky(f, back)
        m:SetFrameStrata(PORTRAIT_STRATA)
        m:SetFrameLevel(math.max(0, f:GetFrameLevel() - 1))
        local side = S / math.sqrt(2)
        m:SetSize(side, side)
        PlaceCenter(f, m, cx, cy)
        m:EnableMouse(false)
        if m.HasScript and m:HasScript("OnModelLoaded") then
            m:SetScript("OnModelLoaded", function(self) f.modelLoaded = true; FitCamera(self, f.unit) end)
        end
        back:Hide(); m:Hide()
        f.portraitBack, f.model = back, m
        if THR.STORMY[spec.unit] then THR.BuildStorm(f, fd, cx, cy) end
    end
    -- a mob's marks (target and target of target): a skull over the ring at
    -- noon, one per kind, and the rares' burning star over its blood one
    if spec.unit == "target" or spec.unit == "targettarget" then
        f.marks = {}
        for k, m in pairs(THR.MARK) do
            local box = S * m[2]
            f.marks[k] = Art(f, "OVERLAY", k == "glow" and 5 or 4, m[1] .. (S > 60 and "" or "_s"), { 1, 1, 1 }, 1, false,
                cx - box / 2, cy - S * m[3] - box / 2, box, box)
            f.marks[k]:Hide()
        end
        f.marks.glow:SetAlpha(0)
    end
    -- The crest's rim, rings, marks and hit number on their own frame just
    -- above this one: a 3D model draws over its parent frame's own art, even
    -- from a lower strata, but another frame above it covers it (user Dec 21
    -- 11:27, the red-square test). So the rim trims the model's square to the
    -- face circle (shoulders and wings stayed outside it in 1.23.3).
    local cover = CreateFrame("Frame", nil, f)
    cover:SetAllPoints(f)
    cover:SetFrameLevel(f:GetFrameLevel() + 1)
    cover:EnableMouse(false)
    f.cover = cover
    for _, t in ipairs({ f.crestRim, f.crestGold, f.crestGold3d, f.hitNumber }) do   -- (crestDark stays: it's behind the flat face)
        if t then t:SetParent(cover) end
    end
    for _, t in pairs(f.marks or {}) do t:SetParent(cover) end
    -- The threat ring: water, warm amber and fire flipbooks on the cover
    -- frame, so they hide the 3D model's corners (it's a square; its corners
    -- reach the crest's edge, under the ring). Two textures each, cross-
    -- fading frame to frame. A gold line rings the face. The badges sit over
    -- it all. (The old thin colored ring is gone: until 1.28.1 it was only
    -- made invisible, and coloring it for a mob's level made it show again.) On every crest
    -- from 1.28.0 (Dec 22 14:23-14:40): the target's shows your threat on it,
    -- the target-of-target's stays calm water; a mob's level color moved to
    -- its two hex badges (and its name), off the old thin ring.
    do
        f.tring = {}
        for k, sub in pairs({ water = 1, amber = 2, fire = 3 }) do
            local pair = {}
            for n = 1, 2 do
                local t = Art(f, "ARTWORK", sub, "thr_" .. k, { 1, 1, 1 }, 1, false, cx - R * THR.SPILL, cy - R * THR.SPILL, S * THR.SPILL, S * THR.SPILL)
                t:SetParent(cover); t:SetTexCoord(0, 0.25, 0, 0.25); t:SetAlpha(k == "water" and 1 or 0)
                pair[n] = t
            end
            f.tring[k] = pair
        end
        local gd = 2 * R * THR.RING_IN / 0.97        -- the gold art's ring sits at 97% of its box
        f.ringGold = Art(f, "ARTWORK", 4, "crest" .. S .. "_gold", GOLD, 1, false, cx - gd / 2, cy - gd / 2, gd, gd)
        f.ringGold:SetParent(cover); f.ringGold:Hide()
    end
    -- The threat hex (target only; user Dec 22 05:09-06:08, E of
    -- mock/badges_hires.py): your threat on it as a %, at about 2 o'clock
    -- (1 o'clock until 1.28.2), up and away from the bars, clear of the
    -- skull at noon and the PvP swords below. Its rim takes the target ring's color; inside,
    -- it fills from the bottom with your threat like the bars fill: gray,
    -- amber when you're close, the blood's red when it's on you. (Until
    -- 1.27.0: a round gem in the state's color.)
    if spec.unit == "target" then
        local GR = 24
        local a = math.rad(38)
        local gx, gy = cx - R * math.cos(a), cy - R * math.sin(a)   -- mirrored: up and outward
        local gm = CreateFrame("Frame", nil, f)
        gm:SetFrameLevel(f:GetFrameLevel() + 4)
        gm:SetSize(GR, GR)
        gm:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - gx) or gx, -gy)
        gm:EnableMouse(false)
        local function Img(layer, sub, file, color, size, dy)
            local t = gm:CreateTexture(nil, layer, nil, sub)
            t:SetTexture(ART .. file)
            t:SetVertexColor(color[1], color[2], color[3], 1)
            if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
            t:SetSize(size, size); t:SetPoint("CENTER", 0, dy or 0)
            return t
        end
        gm.halo = Img("BACKGROUND", -1, "badge_disc", THR.RED, GR + 10); gm.halo:SetAlpha(0)
        gm.shadow = Img("BACKGROUND", 0, "badge_hex", { 0, 0, 0 }, GR + 2, -1); gm.shadow:SetAlpha(0.55)
        gm.ring = Img("ARTWORK", 0, "badge_hex_rim", BLUE, GR)          -- the rim: the target ring's color
        Img("ARTWORK", 1, "badge_hex_face", { 1, 1, 1 }, GR)
        -- the fill: the bottom part of a hex the badge's size, cut at the level
        gm.fill = gm:CreateTexture(nil, "ARTWORK", nil, 2)
        gm.fill:SetTexture(ART .. "badge_hex_fill")
        if gm.fill.SetSnapToPixelGrid then gm.fill:SetSnapToPixelGrid(false); gm.fill:SetTexelSnappingBias(0) end
        gm.fill:SetPoint("BOTTOM", gm, "CENTER", 0, -GR / 2)
        gm.fill:SetWidth(GR)
        gm.surface = gm:CreateTexture(nil, "ARTWORK", nil, 3)            -- the fill's lit top edge
        gm.surface:SetTexture("Interface\\Buttons\\WHITE8X8")
        gm.surface:SetHeight(1)
        gm.size = GR
        gm.text = gm:CreateFontString(nil, "OVERLAY")
        gm.text:SetFontObject(BADGE_FONT)
        gm.text:SetTextColor(1, 1, 1)
        gm.text:SetPoint("CENTER", 0.5, 0)
        THR.HexFill(gm, 0, nil)
        gm:Hide()
        f.threatGem = gm
        THR.LQ.MakeGems(f, cx, cy, R)              -- combo points in the ring (LIQUID BARS)
    end

    -- Badge at 6 o'clock: the level (a hex since 1.27.0: gold numbers; the
    -- rim blue, or the target ring's color on the target). Drawn on its own
    -- small frame so it sits above the ring; it never fades.
    if spec.badge then
        local BD = S > 60 and 20 or 16          -- a little smaller on the pet's crest
        local RD = BD + 3
        local b = CreateFrame("Frame", nil, f)
        b:SetFrameLevel(f:GetFrameLevel() + 4)
        b:SetSize(RD, RD)
        b:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - cx) or cx, -(cy + R - 1))
        local function Img(layer, sub, file, color, size)
            local t = b:CreateTexture(nil, layer, nil, sub)
            t:SetTexture(ART .. file)
            t:SetVertexColor(color[1], color[2], color[3], 1)
            if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
            t:SetSize(size, size)
            t:SetPoint("CENTER")
            return t
        end
        if spec.badge == "level" then
            -- a hex (user Dec 22, E of mock/badges_hires.py; a coin until
            -- 1.27.0): its rim blue on your crests, the target ring's color
            -- on the target; gold numbers on a navy face everywhere
            local HX = BD + 2
            b.shadow = Img("BACKGROUND", 0, "badge_hex", { 0, 0, 0 }, HX + 2); b.shadow:SetAlpha(0.55)
            b.shadow:ClearAllPoints(); b.shadow:SetPoint("CENTER", 0, -1)
            b.disc = Img("ARTWORK", 0, "badge_hex_rim", BLUE, HX)
            b.face = Img("ARTWORK", 1, "badge_hex_face", { 1, 1, 1 }, HX)
            -- "??" (far too high to tell): a red ring around a black center,
            -- the same outer size as the badge, so it reads as a warning.
            b.warnRing = Img("ARTWORK", 2, "badge_disc", { 1, 0.13, 0.13 }, RD)
            b.warnHole = Img("ARTWORK", 3, "badge_disc", { 0.04, 0.04, 0.055 }, RD * 0.62)
            b.warnRing:Hide(); b.warnHole:Hide()
            b.skull = Img("OVERLAY", 2, "badge_skull", { 1, 1, 1 }, BD)    -- a boss's level
            b.skull:Hide()
            b.text = b:CreateFontString(nil, "OVERLAY")
            b.text:SetFontObject(BADGE_FONT)
            b.text:SetTextColor(1, 1, 1)
            -- Fira's digits sit a little left in their own space (measured
            -- in game: about 1 to 1.5 pixels), so nudge them right to center.
            b.text:SetPoint("CENTER", 1, 0)
        end
        f.badge = b
    end

    -- PvP flag (user, Dec 8 11:22-11:50; mock/pvp_mmswords.py, B): the
    -- minimap's crossed flame swords (the same flipbooks, gold under silver,
    -- silver 9 frames behind) down and to the outer side of the crest, just
    -- under the blue ring; on your frame the time left in front while the
    -- flag wears off. A soft dark copy behind them, so they read on bright
    -- ground. Shown by UpdatePvP; /af pvptest shows them without a flag.
    if spec.unit == "player" or spec.unit == "target" then
        local D = R * 1.15                      -- the art's square (160 px of a 200 px cell)
        local dist = R * 1.45 * 0.7071          -- 225 degrees (315 when mirrored), 1.45 radii out
        local p = CreateFrame("Frame", nil, f)
        p:SetFrameLevel(f:GetFrameLevel() + 4)
        p:SetSize(D, D)
        p:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - (cx - dist)) or (cx - dist), -(cy + dist))
        local C = D * 200 / 160                 -- a whole cell; the art sits 2 px left of and 12 px over its middle
        p.tex = {}
        for i, look in ipairs({ { "mm_sword_x_gold", "BACKGROUND", 0, true }, { "mm_sword_x_silver", "BACKGROUND", 1, true },
                                { "mm_sword_x_gold", "ARTWORK", 0 }, { "mm_sword_x_silver", "ARTWORK", 1 } }) do
            local t = p:CreateTexture(nil, look[2], nil, look[3])
            t:SetTexture(ART .. look[1])
            local size = look[4] and C * 1.08 or C
            t:SetSize(size, size)
            t:SetPoint("CENTER", p, "CENTER", 2 / 160 * D, -12 / 160 * D)
            if look[4] then t:SetVertexColor(DARK[1], DARK[2], DARK[3]); t:SetAlpha(0.7) end
            t.silver = (look[1] == "mm_sword_x_silver")
            p.tex[i] = t
        end
        p.time = p:CreateFontString(nil, "OVERLAY")
        p.time:SetFontObject(PVP_FONT)
        p.time:SetTextColor(1, 1, 1)
        p.time:SetPoint("CENTER", p, "CENTER", 1, -0.04 * D)
        p.flipT, p.step = 0, -1
        local function Step(i)
            for _, t in ipairs(p.tex) do
                local j = (i + (t.silver and 9 or 0)) % 24
                local r, c = math.floor(j / 5), j % 5
                t:SetTexCoord(c * 200 / 1024, (c + 1) * 200 / 1024, r * 200 / 1024, (r + 1) * 200 / 1024)
            end
        end
        Step(0)
        p:SetScript("OnUpdate", function(self, e)   -- 12 frames a second, only while shown
            self.flipT = (self.flipT + e) % 2
            local i = math.floor(self.flipT * 12) % 24
            if i ~= self.step then self.step = i; Step(i) end
        end)
        p:Hide()
        f.pvp = p
    end

    -- Medallions (AetherFrames 1.28.0; Dec 22 13:46-14:47, mock/medal_set.py
    -- and mock/hp_gap_follows.py): 128-px art from tools/gen_medal_art.py to
    -- match the hex badges: a gold metal rim, and the class glyph engraved in
    -- the frames' own gold on a navy face; on your pet's crest, its happiness
    -- face (gold, blue or red) with a soft shine. Centred on the ring's
    -- middle (THR.MEDAL_AT of the radius): the class on the ring's far side
    -- (away from the bars), the pet's face on the bar side, a little smaller.
    -- (Until 1.28.0: 64-px flat art at the crest's edge, over the bars' start.)
    if spec.badge == "level" then
        local happy = spec.medal == "happy"
        local MD = (S > 60 and 23 or 17) * (happy and 0.85 or 1)
        local X = cx + (happy and 1 or -1) * R * THR.MEDAL_AT
        local m = CreateFrame("Frame", nil, f)
        m:SetFrameLevel(f:GetFrameLevel() + 4)
        m:SetSize(MD, MD)
        m:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - X) or X, -cy)
        local function Img(layer, sub, file, color, alpha)
            local t = m:CreateTexture(nil, layer, nil, sub)
            t:SetTexture(ART .. file)
            t:SetVertexColor(color[1], color[2], color[3], alpha or 1)
            if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
            t:SetAllPoints(m)
            return t
        end
        Img("BACKGROUND", 0, "medal_shadow", { 0, 0, 0 }, 0.8)
        Img("BORDER", 0, "medal_rim", GOLD)
        if happy then
            -- happy (gold, smile), content (blue, straight), unhappy (red, frown)
            m.layers = {}
            for i, look in ipairs({ { "face_sad", { 0.90, 0.20, 0.20 } }, { "face_neutral", BLUE }, { "face_happy", GOLD } }) do
                m.layers[i] = { Img("ARTWORK", i, "face_disc", look[2]), Img("OVERLAY", i, look[1], { 0.07, 0.07, 0.09 }) }
            end
            Img("OVERLAY", 7, "face_gloss", { 1, 1, 1 })
            m:Hide()
            f.happyMedal = m
        else
            Img("ARTWORK", 0, "medal_face", { 1, 1, 1 })
            m.glyphShadow = Img("ARTWORK", 1, "medal_glyphshadow_hunter", { 0, 0, 0 })
            m.glyph = Img("OVERLAY", 0, "class_hunter", GOLD)
            m:Hide()
            f.classMedal = m
        end
    end

    -- Name row: name, level, and a gold line notched to the ring.
    local gapR = R + 3                                   -- bars and lines stop 3 short of the ring
    local barRight = cx + spec.capW - spec.padRight
    local textX = cx + spec.textInset
    local y = capTop + spec.padTop
    local nameFS = f:CreateFontString(nil, "OVERLAY")
    nameFS:SetFontObject(spec.small and NAME_FONT_SM or NAME_FONT)
    nameFS:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
    nameFS:SetJustifyH(f.mirror and "RIGHT" or "LEFT")
    nameFS:SetWordWrap(false)
    Place(f, nameFS, textX, y, barRight - textX - (spec.badge == "level" and 0 or 30), spec.nameH - 2)
    f.nameFS = nameFS
    local levelFS = f:CreateFontString(nil, "OVERLAY")
    levelFS:SetFontObject(spec.small and NAME_FONT_SM or NAME_FONT)
    levelFS:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
    levelFS:SetJustifyH(f.mirror and "LEFT" or "RIGHT")
    Place(f, levelFS, barRight - 30 - 5, y, 30, spec.nameH - 2)
    f.levelFS = levelFS
    local lineY = y + spec.nameH - 1
    local lineX = Circle(cx, gapR, lineY + 0.5 - cy)
    local line = Tex(f, "OVERLAY", 0, GOLD, 0.7, false)  -- part of the text: stays solid
    Place(f, line, lineX, lineY, FarX(lineY + 0.5 - cy) - lineX, 1)
    y = y + spec.nameH

    -- Bars: a smooth background and outline (cut to the ring's curve and the
    -- rounded end), and one status bar clipped to the same shape by a mask,
    -- so the fill sweeps cleanly across both curves.
    f.bars = {}
    for i, b in ipairs(spec.bars) do
        y = y + b.gap
        local bar = { kind = b.kind }
        Art(f, "BORDER", 1, "bar_" .. key .. "_" .. i .. "_bg", BARBG, 0.5, true, cx, y, spec.capW, b.h, true)
        Art(f, "BORDER", 2, "bar_" .. key .. "_" .. i .. "_edge", BLUE, 0.35, true, cx, y, spec.capW, b.h, true)
        -- the fill's rect: the inner shape's left- and rightmost points
        -- (same formula as the art generator)
        local P0 = math.min(Circle(cx, gapR + 1, (y + 1) - cy), Circle(cx, gapR + 1, (y + b.h - 1) - cy))
        local lo, hi = (y + 1) - cy, (y + b.h - 1) - cy
        local dmin = (lo <= 0 and hi >= 0) and 0 or math.min(math.abs(lo), math.abs(hi))
        local P1 = xc - 1
        if dmin < rr - 5 then P1 = math.max(P1, xc + math.sqrt((rr - 5) ^ 2 - dmin ^ 2)) end
        local sb = CreateFrame("StatusBar", nil, f)
        sb:SetStatusBarTexture("Interface\\Buttons\\WHITE8X8")
        if f.mirror and sb.SetReverseFill then sb:SetReverseFill(true) end
        Place(f, sb, P0, y + 1, P1 - P0, b.h - 2)
        bar.sbw = P1 - P0
        sb:SetMinMaxValues(0, 1)
        sb:SetValue(1)
        local fillTex = sb:GetStatusBarTexture()
        local shape
        if fillTex then
            if fillTex.SetSnapToPixelGrid then fillTex:SetSnapToPixelGrid(false); fillTex:SetTexelSnappingBias(0) end
            if fillTex.AddMaskTexture and f.CreateMaskTexture then
                local mask = f:CreateMaskTexture()
                shape = mask
                mask:SetTexture(ART .. "bar_" .. key .. "_" .. i .. (f.mirror and "_maskm" or "_mask"),
                    "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
                mask:SetAllPoints(sb)
                fillTex:AddMaskTexture(mask)
            end
        end
        bar.sb = sb
        f.soft[#f.soft + 1] = sb
        THR.LQ.Make(f, bar, sb, fillTex, shape, b.h - 2)        -- the liquid (LIQUID BARS)

        if b.text then
            local left = f:CreateFontString(nil, "OVERLAY")
            left:SetFontObject(THR.BAR_FONT)
            left:SetJustifyH("LEFT")
            local right = f:CreateFontString(nil, "OVERLAY")
            right:SetFontObject(THR.BAR_FONT)
            right:SetJustifyH("RIGHT")
            -- text lives on a frame above the bar so the bar's fading leaves it solid
            local holder = CreateFrame("Frame", nil, f)
            holder:SetFrameLevel(f:GetFrameLevel() + 3)
            holder:SetAllPoints(f)
            left:SetParent(holder); right:SetParent(holder)
            Place(f, left, textX, y, 90, b.h)
            Place(f, right, barRight - 5 - 90, y, 90, b.h)
            if f.mirror then left:SetJustifyH("RIGHT"); right:SetJustifyH("LEFT") end
            bar.pctFS, bar.valFS = left, right
        end
        f.bars[#f.bars + 1] = bar
        y = y + b.h
    end
    f.capBottom = capTop + capH
    f.capTop = capTop
    f:Hide()
    frames[spec.unit] = f
    return f
end

-- ==========================================
-- LIQUID BARS (1.26.0; user Dec 21 15:19-21:27, mocks in mock/)
-- ==========================================
-- Health is the blood from the user's own tube; mana, rage, energy and focus
-- each have their own liquid (tools/gen_liquid_bars.py). Each bar keeps its
-- status bar, now invisible: the liquid is drawn full width under two masks,
-- the bar's shape and an ending anchored to the fill's edge, so it follows
-- the value even when the game hides the numbers in combat.
--   blood   the user's tube, in order: a calm vial rocking gently at rest;
--           when health is lost (UNIT_COMBAT, or a readable drop) the
--           strike plays: the blood is slammed toward the full end, the
--           value end empties, droplets fly off it; then it plays back and
--           the blood pools back in
--   mana    drifts slowly out of combat, flows in it (eases between)
--   mana, rage, energy, focus   the mana bar's long ending: the fade starts
--           14 px before the value, strands run up to 18 px past it
--   rage    a fireball rolls from the full end to the value when rage comes in
--   energy  lightning; each regen tick lands a full-length strike
-- Rage and energy gains are seen only while the numbers are readable.
THR.LQ = {}
do
local LQ = THR.LQ
LQ.ART = {   -- atlas, cells, loop (s), atlas height
    blood  = { "liq_blood", 85, 2.83, 256 },
    full   = { "liq_blood_full", 17, 0.57, 64 },  -- the blood's full bar at rest
    mana   = { "liq_mana", 128, 8.93, 256 },
    rage   = { "liq_rage", 48, 1.6, 128 },
    energy = { "liq_energy", 64, 2.0, 128 },
    focus  = { "liq_focus", 64, 6.0, 128 },
}
LQ.POWER = { MANA = "mana", RAGE = "rage", ENERGY = "energy", FOCUS = "focus" }
LQ.EDGE = 18                    -- the ending mask reaches this far past the value
LQ.FAR = 1.10                   -- the blood's length, of the bar's (its far end under the crest)
LQ.ENDSTEP = 0.15               -- the strands' frames (32, a 4.8 s loop)
LQ.clock = 0
local CLAMP = "CLAMPTOBLACKADDITIVE"
function LQ.On() return db ~= nil and db.liquidBars ~= false end
-- cell i of an atlas: 8 cells of 256 x 16 per row, H tall
-- flip: upside down as well (the full blood bar, so its sealed end's blood
-- settles at the bottom: user Dec 22 08:41-09:13)
function LQ.Cell(t, i, H, mirror, flip)
    local key = i + H * 1000 + (mirror and 0.5 or 0) + (flip and 0.25 or 0)   -- the same cell as last frame: nothing to do
    if t.lqCell == key then return end
    t.lqCell = key
    local k, r = i % 8, math.floor(i / 8)
    local u0, u1, v0, v1 = k / 8, (k + 1) / 8, r * 16 / H, (r + 1) * 16 / H
    if flip then v0, v1 = v1, v0 end
    if mirror then t:SetTexCoord(u1, u0, v0, v1) else t:SetTexCoord(u0, u1, v0, v1) end
end
-- Put mask m on every texture the bar's ending shapes (in place of the one
-- there). The long ending's 32 frames are 32 mask objects, each with its own
-- file set once (1.27.5): setting a new file on one mask every 0.15 s left it
-- empty for a frame now and then (the bar blinked out, user Dec 22 09:21), and
-- one atlas stepped by texture coordinates went blank in game (10:02).
function LQ.UseMask(L, m)
    if not m or L.curMask == m then return end
    for _, t in ipairs(L.masked) do
        if L.curMask then t:RemoveMaskTexture(L.curMask) end
        t:AddMaskTexture(m)
    end
    L.curMask = m
end
function LQ.Make(f, bar, sb, fillTex, shape, h)
    if not (fillTex and fillTex.AddMaskTexture and f.CreateMaskTexture) then return end
    local L = { f = f, sb = sb, fill = fillTex, mirror = f.mirror, h = h, seed = (#f.bars + 1) * 1.7, s = 0, v = 0, drops = {} }
    local em = f:CreateMaskTexture()
    em:SetSize(256, h)
    if f.mirror then em:SetPoint("LEFT", fillTex, "LEFT", -LQ.EDGE, 0)
    else em:SetPoint("RIGHT", fillTex, "RIGHT", LQ.EDGE, 0) end
    L.endMask = em
    L.masked = {}
    local function T(layer, sub, ending)
        local t = f:CreateTexture(nil, layer, nil, sub)
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        t:SetAllPoints(sb)
        if shape then t:AddMaskTexture(shape) end
        if ending then t:AddMaskTexture(em); L.masked[#L.masked + 1] = t end
        t:Hide()
        return t
    end
    L.curMask = em
    if bar.kind ~= "health" then         -- the long ending's frames, loaded once (LQ.UseMask)
        L.ends = {}
        for k = 0, 31 do
            local m = f:CreateMaskTexture()
            m:SetSize(256, h)
            if f.mirror then m:SetPoint("LEFT", fillTex, "LEFT", -LQ.EDGE, 0)
            else m:SetPoint("RIGHT", fillTex, "RIGHT", LQ.EDGE, 0) end
            m:SetTexture(string.format("%s%s%02d", ART, f.mirror and "liq_endm_" or "liq_end_", k), CLAMP, CLAMP)
            L.ends[k] = m
        end
    end
    L.a, L.b = T("ARTWORK", 2, true), T("ARTWORK", 3, true)          -- the liquid: a frame and the next fading in
    L.x1, L.x2 = T("ARTWORK", 4, true), T("ARTWORK", 5, true)        -- energy: bolts; blood: the full bar
    L.glass = T("ARTWORK", 6, true); L.glass:SetTexture(ART .. "liq_glass")
    L.big = T("ARTWORK", 7, true); L.big:SetTexture(ART .. "liq_bolt_big")
    L.ball = T("OVERLAY", 1, true); L.ball:SetTexture(ART .. "liq_fireball"); L.ball:ClearAllPoints()
    L.rim = T("ARTWORK", 7, false); L.rim:SetTexture(ART .. "liq_rim"); L.rim:ClearAllPoints()
    L.rim:SetSize(math.max(2, h / 2), h)
    if f.mirror then L.rim:SetPoint("LEFT", fillTex, "LEFT", 0, 0); L.rim:SetTexCoord(1, 0, 0, 1)
    else L.rim:SetPoint("RIGHT", fillTex, "RIGHT", 0, 0) end
    if bar.kind == "health" then
        for i = 1, 10 do
            local d = f:CreateTexture(nil, "OVERLAY", nil, 2)
            d:SetTexture(ART .. "liq_drop"); d:SetVertexColor(1, 0.35, 0.29, 1)
            if shape then d:AddMaskTexture(shape) end
            d:Hide(); L.drops[i] = d
        end
    end
    if bar.kind == "health" then           -- the vial's struck end rides the value's edge (its full end runs back under the crest)
        -- 10% longer than the bar: the art's far end (a curved tube end)
        -- lies under the crest, cut away by the bar's shape, so the blood
        -- runs solid to the ring (Dec 22 13:55: an empty-looking spot by the
        -- portrait on every frame, at full health)
        local w = (bar.sbw or 190) * LQ.FAR
        for _, t in ipairs({ L.a, L.b, L.x1, L.x2 }) do
            t:ClearAllPoints(); t:SetSize(w, h)
            if f.mirror then t:SetPoint("LEFT", fillTex, "LEFT", 0, 0) else t:SetPoint("RIGHT", fillTex, "RIGHT", 0, 0) end
        end
    end
    bar.liq = L
    LQ.SetKind(bar, bar.kind == "health" and "blood" or "mana")
end
function LQ.SetKind(bar, kind)
    local L = bar.liq
    if not L or L.kind == kind then return end
    L.kind = kind
    local art = LQ.ART[kind]
    L.a:SetTexture(ART .. art[1]); L.b:SetTexture(ART .. art[1])
    L.a.lqCell, L.b.lqCell, L.x1.lqCell, L.x2.lqCell = nil, nil, nil, nil   -- a new atlas: set the cells again
    if kind == "energy" then L.x1:SetTexture(ART .. "liq_bolts")
    elseif kind == "blood" then L.x1:SetTexture(ART .. "liq_blood_full"); L.x2:SetTexture(ART .. "liq_blood_full") end
    L.endIdx = nil
    -- blood: the hard tube end; the others: the long ending's frames (LQ.UseMask)
    if kind == "blood" then
        L.endMask:SetTexture(ART .. (L.mirror and "liq_endhm" or "liq_endh"), CLAMP, CLAMP)
        LQ.UseMask(L, L.endMask)
    elseif L.ends then
        LQ.UseMask(L, L.ends[0])
    end
    L.glass:SetAlpha(kind == "blood" and 1 or 0.6)
    local was = L.shown; L.shown = nil
    if was then LQ.Show(bar, true) end
end
function LQ.Show(bar, on)
    local L = bar.liq
    if not L or on == L.shown then return end
    L.shown = on
    L.fill:SetAlpha(on and 0 or 1)
    L.a:SetShown(on); L.b:SetShown(on); L.glass:SetShown(on)
    L.x1:SetShown(on and (L.kind == "energy" or L.kind == "blood")); L.x2:SetShown(on and L.kind == "blood")
    L.rim:SetShown(on and L.kind == "blood")
    if not on then
        L.big:Hide(); L.ball:Hide()
        for _, d in ipairs(L.drops) do d:Hide() end
    end
end
-- after SetValues: show or hide, and notice rage and energy coming in
function LQ.Value(bar, cur, empty, max)
    local L = bar.liq
    if not L then return end
    local zero = empty or (not IsSecret(cur) and (cur == nil or cur <= 0))
    LQ.Show(bar, LQ.On() and not zero and not bar.plain)
    if IsSecret(cur) or cur == nil then L.prev = nil; return end
    if L.kind == "blood" then
        if L.shown and L.prev and cur < L.prev then LQ.Kick(L, false) end     -- health lost
        if L.prev and cur > L.prev then L.healAt = GetTime() end              -- healed: the blood pools in
        if max ~= nil and not IsSecret(max) then L.atFull = cur >= max end    -- full: the full bar again
    end
    if L.prev and cur > L.prev then
        if L.kind == "rage" then L.ballAt = GetTime()
        elseif L.kind == "energy" then L.tickAt = GetTime(); L.bigCell = math.random(0, 3) end
    end
    L.prev = cur
end
-- the blood is the user's tube, played in order (user Dec 22 03:26: "EXAMINE
-- the blood animation and understand what it represents"): a calm, sealed
-- vial (cells 0-16) until something strikes its value end; then the blood
-- is slammed toward the full end and the value end empties (to cell PEAK).
-- At rest the frames rock gently through the calm vial; health lost plays
-- the strike forward to PEAK and back, so the blood pools back in.
LQ.CALM, LQ.PEAK, LQ.CPS = 16, 65, 30
function LQ.Kick(L, crit)
    local now = GetTime()
    if L.hitAt and now - L.hitAt < 0.15 then return end          -- one hit, one kick
    L.hitAt = now; L.atFull = false
    if L.mode ~= "out" then L.mode = "out"; L.pos = math.max(L.pos or 0, LQ.CALM) end
    L.out = crit and 1.8 or 1.4
    L.spray = {}
    L.sprayLive = true
    for i = 1, #L.drops do                                     -- a few drops fly off the value end
        L.spray[i] = { ts = math.random() * 0.06, x0 = -(0.5 + math.random() * 2), y0 = (math.random() - 0.5) * L.h * 0.5,
            vx = 40 + math.random() * 110, vy = -(6 + math.random() * 20), r = (2.2 + math.random() * 1.2) * L.h / 14 }
    end
end
function LQ.Hit(f, action, flag)
    if not f or not f.bars or not LQ.On() then return end
    if not IsSecret(action) and action ~= "WOUND" then return end
    local L = f.bars[1] and f.bars[1].liq
    if not L or not L.shown or L.kind ~= "blood" then return end
    LQ.Kick(L, not IsSecret(flag) and flag == "CRITICAL")
end
function LQ.InCombat(u)
    if u and UnitAffectingCombat then
        local ok, c = pcall(UnitAffectingCombat, u)
        if ok and not IsSecret(c) then return c and true or false end
    end
    return InCombatLockdown and InCombatLockdown() or false
end
-- the blood's states (user Dec 22 03:43):
--   full, at rest     the full bright bar (liq_blood_full), rocking gently
--   hit               the strike plays forward and back and settles into the
--                     partially empty vial (its glass tip empty at the value)
--   below full, rest  that vial, rocking gently
--   healed            the blood pools in (the vial rocks quicker a moment);
--                     back to full, the vial fills into the full bar
-- A party member too far away: the whole frame is see-through (LQ.DIM), and
-- a picture fading in over the last one no longer covers it, it adds to it:
-- the bar swung from 45% to 70% solid with every picture, about 6 times a
-- second (user Dec 25 13:35: "mana bar flashing/blinking"). So while a frame
-- can be dimmed, the lower picture fades out just as much as the upper one
-- fades in. The game may hide how far they are, so it picks (near, far)
-- itself: never test f.inRange here.
LQ.DIM = 0.45
local canPick = nil                                            -- textures have SetAlphaFromBoolean
function LQ.Alpha(L, t, near, far)
    local f = L.f
    if not f.canDim or canPick == false then t:SetAlpha(near); return end
    if t.SetAlphaFromBoolean then
        canPick = pcall(t.SetAlphaFromBoolean, t, f.inRange, near, far)
        if canPick then return end
    else
        canPick = false
    end
    if not IsSecret(f.inRange) and f.inRange == false then near = far end
    t:SetAlpha(near)
end
-- two pictures, the upper one `up` in (0-1)
function LQ.Fade(L, a, b, up)
    LQ.Alpha(L, a, 1, (1 - up) / (1 - LQ.DIM * up)); LQ.Alpha(L, b, up, up)
end
function LQ.Blood(L, now, dt)
    L.pos = L.pos or 8.5
    local heal = L.healAt and (now - L.healAt) < 1.2 and (1.2 - (now - L.healAt)) or 0
    if L.mode == "out" then                                    -- the strike: slammed left, the end empties
        L.pos = L.pos + dt * LQ.CPS * L.out
        if L.pos >= LQ.PEAK then L.pos, L.mode = LQ.PEAK, "back" end
    elseif L.mode == "back" then                               -- settling into the vial
        L.pos = L.pos - dt * LQ.CPS * 1.8
        if L.pos <= LQ.CALM then L.pos, L.mode, L.restT = LQ.CALM, nil, math.pi end
    else                                                       -- at rest: rocking gently
        L.restT = (L.restT or 0) + dt * (1 + 3 * heal)
        L.pos = 8.5 + 7.5 * math.sin(L.restT * 0.5)
    end
    local art = LQ.ART.blood
    local f0 = math.min(art[2] - 2, math.floor(L.pos))
    LQ.Cell(L.a, f0, art[4], L.mirror); LQ.Cell(L.b, f0 + 1, art[4], L.mirror)
    local up = math.max(0, math.min(1, L.pos - f0))
    -- the full bar over the vial: fades out at once on a hit, fills back in over 0.8 s when full
    local want = (L.atFull ~= false and L.mode == nil) and 1 or 0
    L.fullA = L.fullA or want
    if want > L.fullA then L.fullA = math.min(1, L.fullA + dt / 0.8) elseif want < L.fullA then L.fullA = math.max(0, L.fullA - dt / 0.12) end
    local fa = LQ.ART.full
    local fp = math.min(16, math.max(0, L.pos))
    local g0 = math.min(fa[2] - 2, math.floor(fp))
    -- the full bar at rest: turned over on every frame, so the blood settles
    -- at the bottom (user Dec 22 09:13): yours (and your pet's) with its
    -- sealed end on the right, the target's its mirror image, the end on the
    -- left. The art has that end on the left, hanging from the top.
    local fm = not L.mirror
    LQ.Cell(L.x1, g0, fa[4], fm, true); LQ.Cell(L.x2, g0 + 1, fa[4], fm, true)
    local up2, g, D = math.max(0, math.min(1, fp - g0)), L.fullA, LQ.DIM
    -- far away: each of the four gets its share, seen through the ones above it
    local w1, w2, w3, w4 = (1 - g) * (1 - up), (1 - g) * up, g * (1 - up2), g * up2
    LQ.Alpha(L, L.a, 1, w1 / (1 - D * (w2 + w3 + w4))); LQ.Alpha(L, L.b, up, w2 / (1 - D * (w3 + w4)))
    LQ.Alpha(L, L.x1, g, w3 / (1 - D * w4)); LQ.Alpha(L, L.x2, g * up2, w4)
    if not L.sprayLive then return end                         -- no drops in the air (most frames)
    local live = false
    for i, d in ipairs(L.drops) do
        local p = L.spray and L.spray[i]
        local tt = p and (now - L.hitAt - p.ts) or -1
        if p and tt < 0.75 then live = true end
        if p and tt >= 0 and tt < 0.75 then
            local al = 1 - tt / 0.75
            local x, y = p.x0 + p.vx * tt, p.y0 + p.vy * tt + 55 * tt * tt
            local sz = p.r * (0.6 + 0.4 * al)
            d:ClearAllPoints(); d:SetSize(sz, sz)
            if L.mirror then d:SetPoint("CENTER", L.fill, "LEFT", -x, -y) else d:SetPoint("CENTER", L.fill, "RIGHT", x, -y) end
            d:SetAlpha(al); d:Show()
        else
            d:Hide()
        end
    end
    L.sprayLive = live
end
function LQ.Ball(L, now)
    local dg = L.ballAt and (now - L.ballAt) or 9
    if dg >= 0.6 then L.ball:Hide(); return end
    local prog = 1 - (1 - math.min(dg / 0.38, 1)) ^ 3
    local H = L.h * 1.7; local W = H * 2
    local off = -(1 - prog) * (L.sb:GetWidth() or 150) + W * 0.275    -- the ball's center rolls to the value
    L.ball:ClearAllPoints(); L.ball:SetSize(W, H)
    if L.mirror then L.ball:SetPoint("LEFT", L.fill, "LEFT", -off, 0) else L.ball:SetPoint("RIGHT", L.fill, "RIGHT", off, 0) end
    local fr = math.floor(dg * 20) % 16
    local k, r = fr % 4, math.floor(fr / 4)
    if L.mirror then L.ball:SetTexCoord((k + 1) / 4, k / 4, r / 4, (r + 1) / 4) else L.ball:SetTexCoord(k / 4, (k + 1) / 4, r / 4, (r + 1) / 4) end
    L.ball:SetAlpha(dg < 0.38 and 1 or math.max(0, 1 - (dg - 0.38) / 0.22))
    L.ball:Show()
end
function LQ.Tick(bar, now, clock)
    local L = bar.liq
    if not L or not L.shown then return end
    local art = LQ.ART[L.kind]
    local dt = math.min(0.05, now - (L.flowLast or now)); L.flowLast = now
    if L.kind == "blood" then
        LQ.Blood(L, now, dt)
        return
    elseif L.kind == "mana" then                                   -- mana drifts out of combat, flows in it (user 03:25)
        local want = LQ.InCombat(L.f.unit) and 1 or 0.40          -- (0.12 until Dec 23: "seems very slow"; B of mock/mana_speed.py)
        L.speed = (L.speed or want) + (want - (L.speed or want)) * math.min(1, dt * 1.5)
        L.flow = (L.flow or 0) + dt * L.speed
        clock = L.flow
    end
    local pos = (clock / art[3] % 1) * art[2]
    local f0 = math.floor(pos)
    LQ.Cell(L.a, f0, art[4], L.mirror); LQ.Cell(L.b, (f0 + 1) % art[2], art[4], L.mirror)
    LQ.Fade(L, L.a, L.b, pos - f0)
    local k = math.floor(clock / LQ.ENDSTEP) % 32
    if k ~= L.endIdx then
        L.endIdx = k
        if L.ends then LQ.UseMask(L, L.ends[k]) end
    end
    if L.kind == "energy" then
        LQ.Cell(L.x1, math.floor((clock / 2.0 % 1) * 64), 128, L.mirror)
        local dg = L.tickAt and (now - L.tickAt) or 9
        if dg < 0.3 then
            LQ.Cell(L.big, L.bigCell or 0, 16, L.mirror); L.big:SetAlpha(math.exp(-dg * 9)); L.big:Show()
        else
            L.big:Hide()
        end
    elseif L.kind == "rage" then
        LQ.Ball(L, now)
    end
end
-- combo points: five blood gems set into the target's ring (picked B)
function LQ.MakeGems(f, cx, cy, R)
    local holder = CreateFrame("Frame", nil, f)
    holder:SetFrameLevel(f:GetFrameLevel() + 5)
    holder:SetAllPoints(f)
    if holder.EnableMouse then holder:EnableMouse(false) end
    local g = { holder = holder, n = 0 }
    local size = math.max(6, R * 0.24)
    for i, deg in ipairs({ -4, 12.5, 29, 45.5, 62 }) do
        local a = math.rad(deg)
        local gx, gy = cx + R * 0.90 * math.cos(a), cy + R * 0.90 * math.sin(a)
        local function G(sub, file)
            local t = holder:CreateTexture(nil, "OVERLAY", nil, sub)
            t:SetTexture(ART .. file)
            if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
            t:SetSize(size, size)
            t:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - gx) or gx, -gy)
            return t
        end
        g[i] = { empty = G(1, "gem_cp_empty"), full = G(2, "gem_cp_full"), size = size }
        g[i].full:SetAlpha(0)
    end
    holder:Hide()
    f.comboGems = g
end
function LQ.ComboPoints()
    if GetComboPoints then
        local ok, n = pcall(GetComboPoints, "player", "target")
        if ok and not IsSecret(n) and type(n) == "number" then return n end
    end
    if UnitPower and Enum and Enum.PowerType and Enum.PowerType.ComboPoints then
        local ok, n = pcall(UnitPower, "player", Enum.PowerType.ComboPoints)
        if ok and not IsSecret(n) and type(n) == "number" then return n end
    end
    return 0
end
function LQ.UsesCombo()
    local ok, _, cls = pcall(UnitClass, "player")
    if not ok or IsSecret(cls) then return false end
    if cls == "ROGUE" then return true end
    if cls == "DRUID" then
        local okP, _, tok = pcall(UnitPowerType, "player")
        return okP and not IsSecret(tok) and tok == "ENERGY"
    end
    return false
end
function LQ.Combo(now, dt)
    local tf = frames.target
    local g = tf and tf.comboGems
    if not g then return end
    LQ.cpTick = (LQ.cpTick or 1) + dt
    if LQ.cpTick >= 0.1 then
        LQ.cpTick = 0
        local show = LQ.On() and tf:IsShown() and LQ.UsesCombo()
        g.holder:SetShown(show)
        local n = show and LQ.ComboPoints() or 0
        if n > g.n then g.popAt, g.popI = now, n end
        if n < g.n then g.drainAt, g.drainFrom = now, g.n end
        g.n = n
    end
    if not g.holder:IsShown() then return end
    for i = 1, 5 do
        local q = g[i]
        local a, sc = (i <= g.n) and 1 or 0, 1
        if g.popAt and i == g.popI then
            local u = (now - g.popAt) / 0.25                       -- a new point lands with a pop
            if u < 1 then sc = 1 + 0.45 * (1 - u) * math.cos(u * 3) end
        end
        if g.drainAt and i > g.n and i <= (g.drainFrom or 0) then
            local u = (now - g.drainAt) / 0.35                     -- spent: they drain
            if u < 1 then a = 1 - u end
        end
        q.full:SetAlpha(a); q.full:SetSize(q.size * sc, q.size * sc)
    end
end
function LQ.Update(dt)
    LQ.clock = LQ.clock + dt
    local now = GetTime()
    for _, f in pairs(frames) do
        if f.bars and f:IsShown() then
            for _, bar in ipairs(f.bars) do LQ.Tick(bar, now, LQ.clock) end
        end
    end
    LQ.Combo(now, dt)
end
end
-- crisp bar numbers (user Dec 21 21:11, option 3): Fira SemiBold, no outline,
-- a soft shadow; coin badges with dark numbers
THR.BAR_FONT = MakeFont("AetherFramesBarNumberFont", 11, true)
do
    local ok, set = pcall(THR.BAR_FONT.SetFont, THR.BAR_FONT, "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-SemiBold.ttf", 11, "")
    if ok and set ~= false then THR.BAR_FONT:SetShadowColor(0, 0, 0, 0.9); THR.BAR_FONT:SetShadowOffset(1, -1) end
    for key, size in pairs({ COIN_FONT = 11, COIN_FONT_SM = 9 }) do   -- (the coins retired in 1.27.0; kept for anything still asking)
        local fo = MakeFont("AetherFrames" .. key, size, false)
        fo:SetShadowOffset(0, 0)
        pcall(fo.SetFont, fo, NAME_FILE, size, "")
        THR[key] = fo
    end
end

-- The hex badges (1.27.0): the level numbers' gold, and the threat hex's
-- fill: the bottom pct of the inner hex (the face is 0.85 of the badge, see
-- tools/gen_hex_badges.py), tinted (a color) or the blood's reds ("blood"),
-- with a 1-px lit edge across the hex at the level.
THR.HEX_GOLD = { 1.0, 0.86, 0.45 }
THR.HEX_IN = 0.85 * 0.97
function THR.HexFill(gm, pct, look)
    local G = gm.size
    pct = math.max(0, math.min(1, pct or 0))
    if pct <= 0 or not look then gm.fill:Hide(); gm.surface:Hide(); return end
    local ri = THR.HEX_IN / 2                         -- the inner hex's corner radius, of the badge
    local bot = 0.5 + ri                              -- its bottom, as a texcoord from the top
    local top = bot - 2 * ri * pct
    gm.fill:SetTexCoord(0, 1, top, 1)
    gm.fill:SetHeight(G * (1 - top))
    if look == "blood" then
        gm.fill:SetTexture(ART .. "badge_hex_blood"); gm.fill:SetVertexColor(1, 1, 1, 1)
        gm.surface:SetVertexColor(1.0, 0.11, 0.09, 0.95)
    else
        gm.fill:SetTexture(ART .. "badge_hex_fill"); gm.fill:SetVertexColor(look[1], look[2], look[3], 1)
        gm.surface:SetVertexColor(1, 1, 1, 0.55)
    end
    gm.fill:Show()
    -- the lit edge: as wide as the hex at that height (pointy top and bottom)
    local d = math.abs(0.5 - top) / ri                -- 0 at the middle, 1 at a point
    local w = 2 * ri * 0.866 * (d <= 0.5 and 1 or math.max(0, (1 - d) / 0.5)) * G
    if pct >= 1 or w < 1 then gm.surface:Hide(); return end
    gm.surface:ClearAllPoints()
    gm.surface:SetPoint("CENTER", gm, "TOP", 0, -G * top)
    gm.surface:SetWidth(w)
    gm.surface:Show()
end

-- ==========================================
-- UPDATES
-- ==========================================
local function Thousands(n)
    local s = tostring(math.floor(n + 0.5))
    local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
    return (out:gsub("^,", ""))
end

local function SetValues(bar, cur, max, pctFn, empty)
    if empty or (not IsSecret(max) and (max == nil or max <= 0)) then
        -- Dead, or no power at all (a mob without mana): empty, no numbers.
        bar.sb:SetMinMaxValues(0, 1); bar.sb:SetValue(0)
        THR.LQ.Value(bar, 0, true)
        if bar.pctFS then
            bar.pctFS:SetText("")
            bar.valFS:SetText((empty and not IsSecret(max) and max ~= nil and max > 0) and "0" or "")
        end
        return
    end
    bar.sb:SetMinMaxValues(0, max)
    bar.sb:SetValue(cur)
    THR.LQ.Value(bar, cur, false, max)
    if not bar.pctFS then return end
    if not IsSecret(cur) and not IsSecret(max) then
        bar.valFS:SetText(Thousands(cur))
        bar.pctFS:SetText(math.floor(cur / max * 100 + 0.5) .. "%")
    else
        -- In combat the game may hand out hidden ("secret") numbers: they can be
        -- shown but not worked with, so show the number as is.
        pcall(bar.valFS.SetText, bar.valFS, cur)
        -- The game's percent comes back 0 to 1 unless it's given its 0-to-100
        -- curve (CurveConstants.ScaleTo100); without that curve, skip it.
        if pctFn and CurveConstants and CurveConstants.ScaleTo100 then
            local ok = pcall(function() bar.pctFS:SetFormattedText("%.0f%%", pctFn()) end)
            if not ok then bar.pctFS:SetText("") end
        else
            bar.pctFS:SetText("")
        end
    end
end

local function SetBarColor(bar, r, g, b)
    bar.sb:SetStatusBarColor(r, g, b)
end

-- Level difficulty, Blizzard's five colors: red (5+ levels above you),
-- orange (3-4 above), yellow (within 2), green (lower but still worth
-- experience), gray (too low to give any).
local DIFF = {
    red = { 1, 0.13, 0.13 }, orange = { 1, 0.5, 0.13 }, yellow = { 1, 0.69, 0 },   -- Aether gold: the suite's only yellow
    green = { 0.25, 0.75, 0.25 }, gray = { 0.55, 0.55, 0.55 },
}
local function GrayLevel(my)
    if GetQuestGreenRange then
        local ok, r = pcall(GetQuestGreenRange)
        if ok and not IsSecret(r) and r then return my - r - 1 end
    end
    -- Classic's rule
    if my <= 5 then return 0 end
    if my <= 39 then return my - math.floor(my / 10) - 5 end
    if my <= 59 then return my - math.floor(my / 5) - 1 end
    return my - 12
end
local function Difficulty(lvl)
    local my = UnitLevel("player")
    if IsSecret(my) or not my then return DIFF.yellow end
    local d = lvl - my
    if d >= 5 then return DIFF.red end
    if d >= 3 then return DIFF.orange end
    if d >= -2 then return DIFF.yellow end
    if lvl > GrayLevel(my) then return DIFF.green end
    return DIFF.gray
end

-- The color behind a portrait (storm clouds since Dec 24, a glow before):
--   Enemy mob on the target frame: its level color (the badge's), so the
--     danger shows out of the corner of your eye.
--   Player characters (friendly or not) and friendly NPCs, on the target,
--     the target of target and party frames: their class color (the game's
--     own class colors, but a deeper purple for warlocks: CLASS_CLOUD).
--   You (even as your own target) and your pet: always Aether blue, and so
--     is anything the game won't tell us about.
local function ClassColor(u)
    local ok, _, token = pcall(UnitClass, u)
    if not ok or token == nil or IsSecret(token) then return nil end
    local c
    if C_ClassColor and C_ClassColor.GetClassColor then
        local okC, col = pcall(C_ClassColor.GetClassColor, token)
        if okC and col and col.r then c = { col.r, col.g, col.b } end
    end
    if not c and RAID_CLASS_COLORS and RAID_CLASS_COLORS[token] then
        local col = RAID_CLASS_COLORS[token]; c = { col.r, col.g, col.b }
    end
    local own = c and THR.CLASS_CLOUD[token]
    if own then c = { own[1], own[2], own[3] } end
    if c then c.lift = THR.CLASS_LIFT[token] end
    return c
end
local function Ask(fn, ...)                -- a plain true/false answer, or nil if hidden or failed
    if not fn then return nil end
    local ok, v = pcall(fn, ...)
    if not ok or IsSecret(v) then return nil end
    return v
end
local function GlowColor(f, levelColor)
    local u = f.unit
    if u == "player" or u == "pet" then return nil end
    if Ask(UnitIsUnit, u, "player") or Ask(UnitIsUnit, u, "pet") then return nil end
    local isPlayer = Ask(UnitIsPlayer, u) == true
    local enemy = Ask(UnitCanAttack, "player", u) == true
    if enemy and not isPlayer then
        if u == "target" and db.levelGlow ~= false then return levelColor end
        return nil
    end
    if db.classGlow == false then return nil end
    if isPlayer or not Ask(UnitPlayerControlled, u) then return ClassColor(u) end
    return nil                               -- someone else's pet or guardian
end
-- The storm clouds take it: bright clouds over a dark sky, both in the color.
-- Shaman blue and Warrior brown turn muddy as clouds, so those are lifted.
THR.SKY_BLUE = { 0.30, 0.65, 1.00 }                      -- yours and your pet's: Aether blue, a touch deeper (it turns teal as clouds)
THR.CLASS_LIFT = { SHAMAN = 1.6, WARRIOR = 1.35, WARLOCK = 1.1 }
-- The warlock's own pale blue-violet turns grayish as clouds and passes for a
-- mage's (user, Dec 24 13:36). W3 of mock/warlock_clouds.py: about twice as
-- far from the mage's, and clear of the shaman's, yours, and the paladin's.
THR.CLASS_CLOUD = { WARLOCK = { 0.66, 0.25, 0.95 } }
local function TintGlow(f, c)
    if not f.portraitDisc then return end
    f.glowColor = c
    if f.storm and f.storm.sky then return end           -- a dead pet's sky stays storm gray
    local v, up = c or THR.SKY_BLUE, c and c.lift or 1
    -- Scaled as a whole when it's too bright, never channel by channel: a cut
    -- red would turn Aether gold into lemon yellow.
    local top = math.max(v[1], v[2], v[3]) * 0.98 + 0.165
    local k = math.min(1, 0.86 * up / math.max(1, top))
    local lo, hi = {}, {}
    for i = 1, 3 do
        lo[i] = math.min(1, (v[i] * 0.24 + 0.025) * up)
        hi[i] = math.min(1, (v[i] * 0.98 + 0.165) * k)
    end
    THR.TintSky(f, lo, hi)
end

local function NameColor(unit)
    if UnitIsPlayer(unit) and not UnitIsEnemy("player", unit) then return GOLD end
    local reaction = UnitReaction(unit, "player")
    if UnitIsEnemy("player", unit) or (reaction and reaction <= 3) then return { 1, 0.42, 0.42 } end
    if reaction == 4 then return { 1, 0.69, 0 } end   -- neutral: Aether gold
    return GOLD
end

-- YOUR TARGET'S NAME (user, Dec 26 04:26-04:55): on a mob or NPC the name
-- says why it matters, in the colors it has over its head (purple: a one-of-a-
-- kind quest mob, blue: a quest mob, orange: a rare; white: none of these),
-- and a badge left of it says how it feels about you: a waving hand
-- (friendly), scales (neutral), crossed swords (hostile). Players keep the
-- old colors and get no badge. Art: tools/gen_mood_badges.py.
THR.Mood = { SIZE = 15, GAP = 4, PURPLE = { 0.73, 0.41, 1 }, WHITE = { 0.91, 0.91, 0.93 } }   -- (a lighter purple than over its head: the bar is black)
function THR.Mood.Of(u)
    if db.mobBadge == false then return nil end
    local ok, player = pcall(UnitIsPlayer, u)
    if not ok or IsSecret(player) or player then return nil end
    local okE, enemy = pcall(UnitIsEnemy, "player", u)
    local okR, r = pcall(UnitReaction, u, "player")
    if okE and not IsSecret(enemy) and enemy then return "hostile" end
    if not okR or IsSecret(r) or not r then return nil end
    return r <= 3 and "hostile" or r == 4 and "neutral" or "friendly"
end
function THR.Mood.Color(u)
    local ok, c, kind
    if AetherMarks_NameColor then ok, c, kind = pcall(AetherMarks_NameColor, u) end
    if not (ok and c) then return THR.Mood.WHITE end
    return kind == "named" and THR.Mood.PURPLE or c
end
function THR.Mood.Show(f, mood)
    local M = THR.Mood
    if not mood and not f.mood then return end
    local spec = f.spec
    local wide = spec.capW - spec.padRight - spec.textInset - (spec.badge == "level" and 0 or 30)
    if not f.mood then
        f.mood = f:CreateTexture(nil, "OVERLAY")
        f.mood:SetSize(M.SIZE, M.SIZE)
    end
    f.mood:SetShown(mood ~= nil)
    f.nameFS:SetWidth(mood and wide - M.SIZE - M.GAP or wide)            -- a long name leaves room for it
    if not mood then f.mood.kind = nil; return end
    if f.mood.kind ~= mood then f.mood.kind = mood; f.mood:SetTexture(ART .. "mood_" .. mood) end
    -- beside the name's first letter; where the game hides the name (and its
    -- width), at the end of the longest one
    local w = f.nameFS:GetStringWidth()
    if IsSecret(w) or type(w) ~= "number" then w = wide - M.SIZE - M.GAP end
    w = math.min(w, wide - M.SIZE - M.GAP) + M.GAP
    f.mood:ClearAllPoints()
    if f.mirror then f.mood:SetPoint("RIGHT", f.nameFS, "RIGHT", -w, 0) else f.mood:SetPoint("LEFT", f.nameFS, "LEFT", w, 0) end
end
-- AetherMarks asks for this when your quests change what your target is to you.
function AetherFrames_RefreshTargetName()
    local f = db and frames.target
    if not f or not f:IsShown() or not UnitExists("target") or not THR.Mood.Of("target") or THR.TapDenied("target") then return end
    local c = THR.Mood.Color("target")
    f.nameFS:SetTextColor(c[1], c[2], c[3])
end

local function IsParty(u) return type(u) == "string" and u:match("^party%d$") ~= nil end

-- Offline party members: gray name and bars, "Offline", a gray portrait.
local function Offline(u)
    if not IsParty(u) or not UnitIsConnected then return false end
    local ok, on = pcall(UnitIsConnected, u)
    return ok and not IsSecret(on) and on == false
end

-- A mob someone else tagged first (no credit or loot for you): grayed out,
-- like Blizzard's target frame. Players and pets never count.
local function TapDenied(u)
    local okC, controlled = pcall(UnitPlayerControlled, u)
    if not okC or IsSecret(controlled) or controlled then return false end
    if UnitIsTapDenied then
        local ok, v = pcall(UnitIsTapDenied, u)
        return ok and not IsSecret(v) and v == true
    end
    if UnitIsTapped and UnitIsTappedByPlayer then          -- older clients
        local ok1, tapped = pcall(UnitIsTapped, u)
        local ok2, mine = pcall(UnitIsTappedByPlayer, u)
        local ok3, all = pcall(UnitIsTappedByAllThreatList or function() return false end, u)
        if not (ok1 and ok2 and ok3) or IsSecret(tapped) or IsSecret(mine) or IsSecret(all) then return false end
        return tapped and not mine and not all and true or false
    end
    return false
end

THR.TapDenied = TapDenied
local TAPPED_BAR, TAPPED_NAME = { 0.5, 0.5, 0.5 }, { 0.6, 0.6, 0.6 }

local function UpdateHealth(f)
    local u = f.unit
    if not UnitExists(u) then return end
    local bar = f.bars[1]
    if Offline(u) then
        bar.plain = true; THR.LQ.Show(bar, false)              -- offline: the plain gray bar
        bar.sb:SetMinMaxValues(0, 1); bar.sb:SetValue(1)
        SetBarColor(bar, 0.4, 0.4, 0.4)
        if bar.pctFS then bar.pctFS:SetText("Offline"); bar.valFS:SetText("") end
        return
    end
    local dead = UnitIsDeadOrGhost(u)
    bar.plain = TapDenied(u)                                   -- someone else's mob: the plain gray bar
    SetValues(bar, UnitHealth(u), UnitHealthMax(u), UnitHealthPercent and function()
        return UnitHealthPercent(u, true, CurveConstants and CurveConstants.ScaleTo100)
    end, dead)
    if TapDenied(u) then
        SetBarColor(bar, TAPPED_BAR[1], TAPPED_BAR[2], TAPPED_BAR[3])
    else
        SetBarColor(bar, 0.184, 0.620, 0.267)
    end
end

local function UpdatePower(f)
    local bar = f.bars[2]
    if not bar then return end
    local u = f.unit
    if not UnitExists(u) then return end
    if Offline(u) then
        THR.LQ.Show(bar, false)
        bar.sb:SetMinMaxValues(0, 1); bar.sb:SetValue(0)
        if bar.pctFS then bar.pctFS:SetText(""); bar.valFS:SetText("") end
        return
    end
    local ptype, token = UnitPowerType(u)
    if bar.liq then
        local kind = (not IsSecret(token) and THR.LQ.POWER[token]) or (ptype == 0 and "mana") or (ptype == 1 and "rage")
            or (ptype == 2 and "focus") or (ptype == 3 and "energy") or "mana"
        THR.LQ.SetKind(bar, kind)
    end
    local c = (PowerBarColor and (PowerBarColor[token] or PowerBarColor[ptype])) or { r = 0.11, g = 0.44, b = 0.82 }
    local r, g, b = c.r, c.g, c.b
    if token == "MANA" or ptype == 0 then r, g, b = 0.11, 0.44, 0.82 end
    if token == "FOCUS" or ptype == 2 then r, g, b = 0.88, 0.48, 0.18 end
    SetValues(bar, UnitPower(u), UnitPowerMax(u), UnitPowerPercent and function()
        return UnitPowerPercent(u, ptype, false, CurveConstants and CurveConstants.ScaleTo100)
    end, UnitIsDeadOrGhost(u))
    SetBarColor(bar, r, g, b)
end

-- ==========================================
-- PORTRAITS
-- ==========================================
-- 3D (db.portrait3d): the unit's live model on a soft Aether-blue glow, so
-- dark pets and targets stand out. The game's flat 2D portrait (with the
-- black background it bakes in) is the fallback: offline units (in gray),
-- units out of sight, and units the game won't give a model for (some in
-- instances).
local portraitTest = false      -- /af portraits test: 3D everywhere, no fallbacks (to check models in game)
-- The crest's pieces for a 3D face (on) or the flat one (off). With the
-- threat ring (you, pet, party) the ring itself hides the model's corners
-- and its gold line rings the bigger face; elsewhere the dark rim and the
-- gold ring hugging its hole do (Dec 15 look B).
function THR.Crest3D(f, on, sky)
    if f.tring then
        f.crestRim:Hide(); f.crestGold3d:Hide()
        f.ringGold:SetShown(on); f.crestGold:SetShown(not on)
    else
        f.crestRim:SetShown(on); f.crestGold3d:SetShown(on); f.crestGold:SetShown(not on)
    end
    f.crestDark:SetShown(not on and not sky)      -- it would cover the clouds behind a flat face
end
AetherFrames_Crest3DTest = THR.Crest3D   -- for tests
local function Show2D(f, why)
    f.faceWhy = why
    if f.model then f.model:Hide(); f.portraitBack:Show() end
    THR.Crest3D(f, false, f.model ~= nil)
    f.face:Show()
    SetPortraitTexture(f.face, f.unit)
    f.faceMode, f.modelCheck, f.trying = "2d", nil, nil
end
-- The 3D face in place of the flat one.
function THR.Show3D(f)
    f.faceMode, f.faceWhy, f.trying, f.noModel = "3d", nil, nil, nil
    f.model:SetAlpha(1)
    f.face:Hide(); THR.Crest3D(f, true)
    PortraitStrata(f)   -- a strata change on the frame would pull them back up
    f.portraitBack:Show(); f.model:Show()
end

-- force: reload the model even if it's the same unit (its look changed, or
-- the frame was hidden). poll: the twice-a-second target-of-target check,
-- which only reloads when it can tell the unit changed.
local function SetFace(f, force, poll)
    local u, m = f.unit, f.model
    local off = Offline(u)
    if f.face.SetDesaturated then f.face:SetDesaturated(off) end
    local okV, vis = pcall(UnitIsVisible, u)
    if not m then Show2D(f, "no model frame (the game refused to make one)"); return end
    if not db.portrait3d then Show2D(f, "flat portraits chosen"); return end
    if not portraitTest then
        if off then Show2D(f, "offline"); return end
        if not okV then Show2D(f, "UnitIsVisible error: " .. tostring(vis)); return end
        if not IsSecret(vis) and not vis then Show2D(f, "unit not visible"); return end
    end
    -- Reloading restarts the model, so only when the unit changes.
    local okG, guid = pcall(UnitGUID, u)
    local key = okG and not IsSecret(guid) and guid or nil
    if not force and f.faceMode == "3d" then
        if key and key == f.faceKey then return end
        if not key and poll then return end
    end
    -- No model last time (user Dec 23 07:59, Wailing Caverns: the target of
    -- target's face was an empty blue disc most of the time: the twice-a-second
    -- check tried 3D again and again, 0.75 s of nothing each time). The flat
    -- face stays: the same unit isn't tried again, and a new one is tried
    -- behind the flat face, which gives way only to a model that loaded.
    if not force and f.noModel and f.faceMode == "2d" then
        if key and key == f.faceKey then return end
        if not key and poll then SetPortraitTexture(f.face, u); return end
    end
    f.modelLoaded = false
    -- Empty the model first (user, Dec 1 02:56: in dungeons enemy portraits
    -- showed "random humans, dwarves": the game wouldn't give a mob's model
    -- there, and the frame kept the last one it had, often a party member).
    -- Now a model that never loads leaves it empty, and the check below
    -- falls back to the flat portrait.
    if m.ClearModel then pcall(m.ClearModel, m) end
    local ok, done = pcall(m.SetUnit, m, u)
    f.setUnitResult = ok and (IsSecret(done) and "hidden" or tostring(done)) or ("error: " .. tostring(done))
    -- WoW Forever's SetUnit answers false even when the model loads (seen in
    -- game, 1.60.1), so only an error counts here; the check below catches a
    -- model that never shows up.
    if not portraitTest and not ok then Show2D(f, "SetUnit " .. f.setUnitResult); return end
    FitCamera(m, u)
    f.faceKey = key
    if f.noModel and not portraitTest then
        Show2D(f, f.faceWhy or "no model last time")
        f.trying = true
        m:SetAlpha(0); m:Show()
    else
        local again = f.noModel
        THR.Show3D(f)
        f.noModel = again
    end
    f.modelCheck = not portraitTest and (GetTime() + 0.75) or nil   -- still no model by then: back to 2D
end

-- Called from the frames' update tick.
local function CheckModel(f)
    if f.trying and f.modelLoaded then f.modelCheck = nil; THR.Show3D(f); return end
    if not f.modelCheck or GetTime() < f.modelCheck then return end
    f.modelCheck = nil
    if f.trying then
        local ok, id = pcall(f.model.GetModelFileID, f.model)
        if ok and not IsSecret(id) and id ~= nil and id ~= 0 then THR.Show3D(f) else f.trying = nil; f.model:Hide(); f.model:SetAlpha(1) end
        return
    end
    if f.modelLoaded or not f.model or not f.model.GetModelFileID then return end
    local ok, id = pcall(f.model.GetModelFileID, f.model)
    if ok and not IsSecret(id) and (id == nil or id == 0) then f.noModel = true; Show2D(f, "no model file " .. tostring(id) .. " after 0.75 s") end
end

-- For /af auras: why each portrait is what it is.
local function PortraitReport(f)
    local m = f.model
    local id = "-"
    if m and m.GetModelFileID then
        local ok, v = pcall(m.GetModelFileID, m)
        id = ok and (IsSecret(v) and "hidden" or tostring(v)) or "error"
    end
    local okV, vis = pcall(UnitIsVisible, f.unit)
    return string.format("%s %s%s | SetUnit %s, model file %s, loaded event %s%s, visible %s",
        f.unit, f.faceMode or "-", f.faceWhy and (" (" .. f.faceWhy .. ")") or "",
        tostring(f.setUnitResult or "-"), id,
        (m and m.HasScript and m:HasScript("OnModelLoaded")) and "yes" or "no",
        f.modelLoaded and " (fired)" or "",
        okV and (IsSecret(vis) and "hidden" or tostring(vis)) or "error")
end

local function UpdateInfo(f, poll)
    local u = f.unit
    if not UnitExists(u) then return end
    f.nameFS:SetText(UnitName(u) or "")
    local off = Offline(u)
    local tapped = not off and TapDenied(u)
    local mood = u == "target" and THR.Mood.Of(u) or nil
    if u == "target" then THR.Mood.Show(f, mood) end
    local c = (off or tapped) and TAPPED_NAME or (mood and THR.Mood.Color(u)) or NameColor(u)
    f.nameFS:SetTextColor(c[1], c[2], c[3])
    if f.face.SetVertexColor then
        local v = tapped and 0.5 or 1                       -- dim the flat portrait, as Blizzard does
        f.face:SetVertexColor(v, v, v)
    end
    if f.face.SetDesaturated then f.face:SetDesaturated(off) end
    local lvl = UnitLevel(u)
    local known = not IsSecret(lvl) and lvl ~= nil and lvl > 0
    local text = known and tostring(lvl) or "??"
    local ok, class = pcall(UnitClassification, u)
    if ok and not IsSecret(class) and (class == "elite" or class == "rareelite" or class == "worldboss") then text = text .. "+" end
    if f.classMedal then
        local okP, isPlayer = pcall(UnitIsPlayer, u)
        local okC, _, token = pcall(UnitClass, u)
        local g = okP and okC and not IsSecret(isPlayer) and isPlayer and not IsSecret(token) and token and CLASS_GLYPH[token]
        if g then
            f.classMedal.glyph:SetTexture(ART .. "class_" .. g)
            f.classMedal.glyphShadow:SetTexture(ART .. "medal_glyphshadow_" .. g)
            f.classMedal:Show()
        else
            f.classMedal:Hide()
        end
    end
    if f.badge and f.badge.text then
        f.levelFS:SetText("")
        f.badge.text:SetText(text)
        -- the hex: gold numbers ("??", far too high to tell: white on a red
        -- rim); the rim blue, or on a mob the ring's color (set below)
        f.badge.text:SetFontObject(#text > 2 and BADGE_FONT_SM or BADGE_FONT)
        if known then f.badge.text:SetTextColor(THR.HEX_GOLD[1], THR.HEX_GOLD[2], THR.HEX_GOLD[3])
        else f.badge.text:SetTextColor(1, 1, 1) end
        local rim = known and BLUE or DIFF.red
        f.badge.disc:SetVertexColor(rim[1], rim[2], rim[3], 1)
        f.badge.warnRing:Hide()
        f.badge.warnHole:Hide()
        f.levelColor = known and Difficulty(lvl) or DIFF.red
        -- a mob: its level color on the hexes' rims, and its marks
        if f.marks then
            local okP, isPlayer = pcall(UnitIsPlayer, u)
            local mob = not (okP and not IsSecret(isPlayer) and isPlayer)
            local cl = (ok and not IsSecret(class) and mob) and class or "normal"
            local boss = cl == "worldboss"
            local ring = (not mob and BLUE) or (boss and DIFF.red) or f.levelColor
            f.ringColor = ring
            f.badge.disc:SetVertexColor(ring[1], ring[2], ring[3], 1)     -- the level hex's rim
            if f.threatGem then f.threatGem.ring:SetVertexColor(ring[1], ring[2], ring[3], 1) end   -- and the threat hex's
            for k in pairs(THR.MARK) do f.marks[k]:SetShown(k == cl) end
            f.marks.glow:SetShown((cl == "rare" or cl == "rareelite") and db.rareGlow ~= false)
            if f.badge.skull then
                f.badge.skull:SetShown(boss)
                if boss then
                    f.badge.text:SetText(""); f.badge.warnRing:Hide(); f.badge.warnHole:Hide()
                end
            end
        end
    else
        f.levelFS:SetText(u == "pet" and "" or text)
    end
    TintGlow(f, off and DIFF.gray or GlowColor(f, f.levelColor or DIFF.red))
    SetFace(f, false, poll)
end

-- PvP flag (see Build): your frame shows the swords while you're flagged,
-- with the time left (m:ss) while the flag wears off; a flagged player you
-- target gets the swords alone (the game only tells your own time left).
-- /af pvptest: a 5:00 countdown without a flag.
local pvpTestUntil
local function PvPTime(left)
    left = math.max(0, math.ceil(left))
    return string.format("%d:%02d", math.floor(left / 60), left % 60)
end
local function Plain(fn, ...)              -- a readable answer, or nil if hidden or failed
    if not fn then return nil end
    local ok, v = pcall(fn, ...)
    if not ok or IsSecret(v) then return nil end
    return v
end
local function UpdatePvP(f)
    local p = f and f.pvp
    if not p then return end
    local show, text = false, ""
    if f.unit == "player" and pvpTestUntil then
        local left = pvpTestUntil - GetTime()
        if left <= 0 then pvpTestUntil = nil else show, text = true, PvPTime(left) end
    end
    if not show and db.pvp and UnitExists(f.unit) then
        local flagged = Plain(UnitIsPVP, f.unit) == true or Plain(UnitIsPVPFreeForAll, f.unit) == true
        if f.unit == "target" then flagged = flagged and Plain(UnitIsPlayer, "target") == true end
        if flagged then
            show = true
            if f.unit == "player" and Plain(IsPVPTimerRunning) == true then
                local ms = Plain(GetPVPTimer)
                -- 301000 (or more): flagged for good (PvP on, or a PvP zone): no time
                if type(ms) == "number" and ms >= 0 and ms < 300500 then text = PvPTime(ms / 1000) end
            end
        end
    end
    p.time:SetText(text)
    if show then p:Show() else p:Hide() end
end
AetherFrames_PvPTest = function(on)
    if on == nil then on = not pvpTestUntil end
    pvpTestUntil = on and (GetTime() + 300) or nil
    UpdatePvP(frames.player)
    return pvpTestUntil ~= nil
end

-- Your pet's storm (see STORM CLOUDS): is this frame showing your dead pet?
function THR.PetDead(f)
    if f.stormTest then
        if GetTime() < f.stormTest then return true end
        f.stormTest = nil
    end
    if db.petStorm == false or not UnitExists(f.unit) or not THR.IsMyPet(f.unit) then return false end
    return Ask(UnitIsDeadOrGhost, f.unit) == true
end
-- Checked ten times a second. A pet that dies or comes back while you watch
-- gets the flash; anything else (a new target, a new pet) switches at once.
function THR.CheckStorm(f)
    local st, now = f.storm, GetTime()
    if not st then return end
    local on = THR.PetDead(f)
    local watched = st.seen and now - st.seen < 0.5 and (f.stormTest or st.testing or (st.wasPet and THR.IsMyPet(f.unit)))
    st.seen, st.wasPet, st.testing = now, THR.IsMyPet(f.unit), f.stormTest ~= nil
    if on ~= (st.on or false) then
        st.on = on
        st.from = watched and now or (now - THR.STORM.swap)
        if on then st.start = THR.Clock() end
    end
end
-- Every frame while there's a storm: how much of it shows, and the flash.
function THR.StormFrame(f)
    local st = f.storm
    local q = math.min(1, (GetTime() - (st.from or 0)) / THR.STORM.swap)
    if not st.on and q >= 1 then
        if st:IsShown() then
            st:Hide(); st.sky = nil
            TintGlow(f, f.glowColor)
            f.face:SetAlpha(1)
            if f.model then f.model:SetAlpha(f.trying and 0 or 1) end
        end
        return
    end
    local k = math.max(0, math.min(1, q * 1.5 - 0.25)); k = k * k * (3 - 2 * k)
    if not st.on then k = 1 - k end
    local sky = k >= 0.5
    if sky ~= (st.sky or false) then                     -- the sky turns under the flash
        st.sky = sky or nil
        if sky then
            THR.TintSky(f, THR.STORM.sky.lo, THR.STORM.sky.hi)
        else TintGlow(f, f.glowColor) end
    end
    THR.PaintStorm(f, THR.Clock() - (st.start or 0))
    local show = sky and 1 or 0                          -- under the flash the pieces trade places
    st.light:SetAlpha(0.55 * show); st.halo:SetAlpha(show); st.wings:SetAlpha(show)
    if not sky then st.bolt:SetAlpha(0); for _, t in ipairs(st.corona) do t:SetAlpha(0) end end
    st.flash:SetAlpha(math.sin(math.pi * q) * 0.95)
    f.face:SetAlpha(1 - show)
    if f.model then f.model:SetAlpha((sky or f.trying) and 0 or 1) end
    st:Show()
end
-- The sky moves about 30 times a second: 3D portraits and storms, not flat
-- faces (the user: "for the flat, let's have a static version").
function THR.Sky(dt)
    THR.skyTick = (THR.skyTick or 0) + dt
    local move = THR.skyTick >= 0.03
    if move then THR.skyTick = 0 end
    for _, f in pairs(frames) do
        if f.clouds and f:IsShown() then
            local storm = f.storm and (f.storm.on or f.storm:IsShown())
            if move and (storm or f.faceMode == "3d") then THR.DriftClouds(f, THR.Clock()) end
            if storm then THR.StormFrame(f) end
        end
    end
end

local function UpdateAll(f)
    if not f or not UnitExists(f.unit) then return end
    UpdateInfo(f); UpdateHealth(f); UpdatePower(f); UpdatePvP(f)
end

-- ==========================================
-- SOLID FRAMES
-- ==========================================
-- Frames don't fade any more (user Dec 21 13:04, "Everything stays solid").
-- ApplyAlpha(f, 1) puts every soft texture at its own brightness and the
-- face solid; it does nothing while that's already so.
local function ApplyAlpha(f, a)
    if f.curAlpha == a then return end
    f.curAlpha = a
    for _, t in ipairs(f.soft) do t:SetAlpha((t.baseAlpha or 1) * a) end
    f.face:SetAlpha(1)
    if f.model then f.model:SetAlpha(1); f.portraitBack:SetAlpha(1) end
end

-- ==========================================
-- BUFF ROW AND PET HAPPINESS
-- ==========================================
-- Gap (frame units) between a capsule's bottom and the icon row under it
-- (buffs/debuffs, and the hawk/totem strip 3 higher). Was 11 before 1.14.1.
local AURA_GAP = 4
local buffRow, buffIcons = nil, {}      -- your row (buffs, then debuffs)
local targetRow, targetIcons = nil, {}  -- the target's row (debuffs, then buffs)
local buffCont, targetCont              -- the same rows drawn by the game (see AURA CONTAINERS)
local MAX_BUFFS = 9
local RED = { 0.85, 0.15, 0.15 }

local function FormatTime(left)
    if left >= 3600 then return math.floor(left / 3600 + 0.5) .. "h" end
    if left >= 60 then return math.floor(left / 60 + 0.5) .. "m" end
    return math.floor(left + 0.5) .. "s"
end

-- One aura icon: a 24px square with a 1px edge, a stack count, and the time
-- left underneath. In combat WoW hides aura numbers from addons ("secret
-- values": addons may display them but not test or do math on them), so the
-- time left is then drawn by a Blizzard countdown under the icon instead.
local function AuraIcon(row, list, i, rightToLeft)
    if list[i] then return list[i] end
    local b = CreateFrame("Frame", nil, row)
    b:SetSize(24, 24 + 14)
    if rightToLeft then b:SetPoint("TOPRIGHT", row, "TOPRIGHT", -(i - 1) * 32, 0)
    else b:SetPoint("TOPLEFT", row, "TOPLEFT", (i - 1) * 32, 0) end
    local edge = b:CreateTexture(nil, "BACKGROUND")
    edge:SetPoint("TOPLEFT"); edge:SetSize(24, 24)
    b.edge = edge
    local icon = b:CreateTexture(nil, "ARTWORK")
    icon:SetPoint("TOPLEFT", 1, -1); icon:SetSize(22, 22)
    icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
    b.icon = icon
    local count = b:CreateFontString(nil, "OVERLAY")
    count:SetFontObject(NUM_FONT)
    count:SetPoint("BOTTOMRIGHT", icon, "BOTTOMRIGHT", 1, -1)
    b.count = count
    local timer = b:CreateFontString(nil, "OVERLAY")
    timer:SetFontObject(TIMER_FONT)
    timer:SetPoint("TOP", edge, "BOTTOM", 0, -1)
    b.timer = timer
    -- Blizzard countdown under the icon (no swipe), for secret timers.
    local ok, cd = pcall(CreateFrame, "Cooldown", nil, b, "CooldownFrameTemplate")
    if ok and cd then
        cd:ClearAllPoints()
        cd:SetPoint("TOP", edge, "BOTTOM", 0, 0)
        cd:SetSize(24, 14)
        if cd.SetDrawSwipe then cd:SetDrawSwipe(false) end
        if cd.SetDrawEdge then cd:SetDrawEdge(false) end
        if cd.SetDrawBling then cd:SetDrawBling(false) end
        if cd.SetHideCountdownNumbers then cd:SetHideCountdownNumbers(false) end
        if cd.SetUseAuraDisplayTime then pcall(cd.SetUseAuraDisplayTime, cd, true) end
        local fs = cd.GetCountdownFontString and cd:GetCountdownFontString()
        if fs then fs:SetFontObject(TIMER_FONT); fs:ClearAllPoints(); fs:SetPoint("TOP", cd, "TOP", 0, -1) end
        cd:Hide()
        b.cd = cd
    end
    b:EnableMouse(true)
    b:SetScript("OnEnter", function(self)
        if not self.unit then return end
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOMRIGHT")
        local done = false
        do
            local fn = self.harmful and GameTooltip.SetUnitDebuffByAuraInstanceID or GameTooltip.SetUnitBuffByAuraInstanceID
            if fn then done = pcall(fn, GameTooltip, self.unit, self.auraID) end
        end
        if not done then pcall(GameTooltip.SetUnitAura, GameTooltip, self.unit, self.index, self.harmful and "HARMFUL" or "HELPFUL") end
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    list[i] = b
    return b
end

-- The auras on a unit, as raw aura tables (never tested field by field, so
-- secret values can't break the list). The table itself is never secret.
local lastAuraError, lastAuraSource
local function ReadAuras(unit, filter, max)
    local out = {}
    -- AuraUtil.ForEachAura is what Blizzard's own buff bar uses, so this is
    -- exactly the list you see there.
    if AuraUtil and AuraUtil.ForEachAura then
        local n = 0
        local ok, err = pcall(AuraUtil.ForEachAura, unit, filter, max, function(d)
            n = n + 1
            if d ~= nil and #out < max then out[#out + 1] = { data = d, index = n, harmful = (filter == "HARMFUL") } end
            return #out >= max
        end, true)
        if ok then lastAuraSource = "ForEachAura"; return out end
        lastAuraError = "ForEachAura: " .. tostring(err)
        out = {}
    end
    lastAuraSource = "GetAuraDataByIndex"
    for i = 1, 40 do
        if #out >= max then break end
        local d
        if C_UnitAuras and C_UnitAuras.GetAuraDataByIndex then
            local ok, r = pcall(C_UnitAuras.GetAuraDataByIndex, unit, i, filter)
            if ok then d = r end
        elseif UnitAura then
            local ok, name, icon, count, _, duration, expires = pcall(UnitAura, unit, i, filter)
            if ok and name ~= nil then d = { icon = icon, applications = count, duration = duration, expirationTime = expires } end
        end
        if d == nil then break end
        out[#out + 1] = { data = d, index = i, harmful = (filter == "HARMFUL") }
    end
    return out
end

local function FillIcon(b, unit, a)
    local d = a.data
    b.unit, b.index, b.harmful = unit, a.index, a.harmful
    b.auraID = d.auraInstanceID
    pcall(b.icon.SetTexture, b.icon, d.icon)
    local c = a.harmful and RED or BLUE
    b.edge:SetColorTexture(c[1], c[2], c[3], 1)
    -- Stack count: Blizzard formats it (works with secret values); else by hand.
    local countSet = false
    if C_UnitAuras and C_UnitAuras.GetAuraApplicationDisplayCount then
        countSet = pcall(function()
            b.count:SetText(C_UnitAuras.GetAuraApplicationDisplayCount(unit, d.auraInstanceID, 2, 99))
        end)
    end
    if not countSet then
        local n = d.applications
        if not IsSecret(n) and n ~= nil and n > 1 then b.count:SetText(tostring(n)) else b.count:SetText("") end
    end
    -- Time left: our own text when the numbers are readable, otherwise
    -- Blizzard's countdown (which can show secret times).
    local dur, exp = d.duration, d.expirationTime
    b.duration, b.expires, b.timerWay = nil, nil, nil
    b.timer:SetText("")
    if not IsSecret(dur) and not IsSecret(exp) and dur ~= nil and exp ~= nil then
        if b.cd then b.cd:Hide() end
        if dur > 0 and exp > 0 then b.duration, b.expires = dur, exp end
    elseif b.cd then
        local shown = false
        if C_UnitAuras and C_UnitAuras.GetAuraDuration and b.cd.SetCooldownFromDurationObject then
            shown = pcall(function()
                b.cd:SetCooldownFromDurationObject(C_UnitAuras.GetAuraDuration(unit, d.auraInstanceID), true)
            end)
        end
        if not shown and b.cd.SetCooldownFromExpirationTime then
            shown = pcall(b.cd.SetCooldownFromExpirationTime, b.cd, exp, dur)
        end
        b.cd:SetShown(shown)
        b.timerWay = shown and "Blizzard countdown" or "none (no countdown API worked)"
    end
    if b.duration then b.timerWay = "own text" elseif not b.timerWay then b.timerWay = "none (no end time)" end
    b:Show()
end

local function FillRow(row, list, unit, auras, rightToLeft)
    local n = 0
    for _, a in ipairs(auras) do
        n = n + 1
        local b = AuraIcon(row, list, n, rightToLeft)
        local ok, err = pcall(FillIcon, b, unit, a)
        if not ok then b:Hide(); n = n - 1; lastAuraError = tostring(err) end
    end
    for i = n + 1, #list do list[i]:Hide(); list[i].unit = nil; if list[i].cd then list[i].cd:Hide() end end
end

-- Up to 9 icons: the `first` kind, then the other kind. Debuffs always keep
-- room for up to 5 icons, so a long buff list can't push them off the row.
local function Pick(unit, firstFilter, secondFilter)
    local first = ReadAuras(unit, firstFilter, MAX_BUFFS)
    local second = ReadAuras(unit, secondFilter, MAX_BUFFS)
    local debuffs = (firstFilter == "HARMFUL") and first or second
    local reserve = math.min(#debuffs, 5)
    local out = {}
    local firstRoom = (firstFilter == "HARMFUL") and MAX_BUFFS or (MAX_BUFFS - reserve)
    for i = 1, math.min(#first, firstRoom) do out[#out + 1] = first[i] end
    for _, a in ipairs(second) do if #out < MAX_BUFFS then out[#out + 1] = a end end
    return out
end

-- ==========================================
-- AURA CONTAINERS
-- ==========================================
-- WoW Forever (like Midnight 12.1) hides aura data from addons in combat,
-- and debuffs mostly exist in combat. Blizzard's AuraContainer draws a
-- unit's auras itself (icon, stacks and time left), so these rows keep
-- working in combat. Each button is styled once, when the game makes it;
-- after that it belongs to the game. Without AuraContainer the rows above
-- are used instead.
local containers, lastContainerError = {}, nil
local function StyleAuraButton(button, size, edgeColor, dispel)
    button:SetSize(size, size)
    local edge = button:CreateTexture(nil, "BACKGROUND")
    edge:SetAllPoints()
    edge:SetColorTexture(edgeColor[1], edgeColor[2], edgeColor[3], 1)
    local icon = button:CreateTexture(nil, "BORDER")
    icon:SetPoint("TOPLEFT", 1, -1); icon:SetPoint("BOTTOMRIGHT", -1, 1)
    icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
    pcall(button.SetIcon, button, icon)
    -- Party debuffs: the edge takes the debuff's type color (magic, curse,
    -- poison, disease), so you can see what you're able to remove.
    if dispel and button.AddDispelTypeTexture and Enum and Enum.CustomAuraButtonDispelTypeTextureStyle then
        local border = button:CreateTexture(nil, "OVERLAY")
        border:SetAllPoints()
        pcall(button.AddDispelTypeTexture, button, border,
            { style = Enum.CustomAuraButtonDispelTypeTextureStyle.Border, showWhenHarmful = true })
    end
    local count = button:CreateFontString(nil, "OVERLAY")
    count:SetFontObject(NUM_FONT)
    count:SetPoint("BOTTOMRIGHT", 1, -1)
    if button.SetApplicationCount then pcall(button.SetApplicationCount, button, count) end
    local timer = button:CreateFontString(nil, "OVERLAY")
    timer:SetFontObject(TIMER_FONT)
    timer:SetPoint("TOP", button, "BOTTOM", 0, -1)
    if button.SetDurationText then pcall(button.SetDurationText, button, timer) end
    if button.SetTooltipAnchorPoint then pcall(button.SetTooltipAnchorPoint, button, "ANCHOR_BOTTOMRIGHT", 0, 0) end
end

-- groups: { { filter, max, edge, dispel } }; o: w, h, size, gap, anchor, growX
local function MakeContainer(key, parent, unit, groups, o)
    if containers[key] ~= nil then return containers[key] or nil end
    local ok, c = pcall(CreateFrame, "AuraContainer", nil, parent, "CustomAuraContainerTemplate")
    if not ok or not c or not c.AddAuraGroup then
        lastContainerError = ok and "AuraContainer not available" or tostring(c)
        containers[key] = false
        return nil
    end
    local good, err = pcall(function()
        c:SetSize(o.w, o.h)
        if c.SetFlowLayoutAnchorPoint then c:SetFlowLayoutAnchorPoint(o.anchor) end
        if c.SetFlowLayoutMaximumLineSize then c:SetFlowLayoutMaximumLineSize(o.w) end
        if c.SetFlowLayoutGrowthDirection then c:SetFlowLayoutGrowthDirection(o.growX, -1) end
        for i, g in ipairs(groups) do
            c:AddAuraGroup(key .. i, g.filter, {
                maxFrameCount = g.max,
                layout = { elementSpacing = o.gap, lineSpacing = 16, groupSpacing = o.gap },
                initializeFrame = function(button) StyleAuraButton(button, o.size, g.edge, g.dispel) end,
            })
        end
        c:SetUnit(unit)
    end)
    if not good then
        lastContainerError = tostring(err)
        c:Hide()
        containers[key] = false
        return nil
    end
    containers[key] = c
    return c
end
local function RefreshContainer(c)
    if c then pcall(c.UpdateAllAuras, c) end
end

local function UpdateTargetAuras()
    if not targetRow then return end
    local show = db.buffs and frames.target and frames.target:IsShown() and UnitExists("target")
    if targetCont then
        targetRow:Hide()
        targetCont:SetShown(show and true or false)
        return
    end
    targetRow:SetShown(show and true or false)
    if not show then return end
    FillRow(targetRow, targetIcons, "target", Pick("target", "HARMFUL", "HELPFUL"), true)
end

local function UpdateBuffs()
    if buffCont then
        if buffRow then buffRow:Hide() end
        buffCont:SetShown(db.myBuffs and frames.player and frames.player:IsShown() or false)
    elseif buffRow then
        buffRow:SetShown(db.myBuffs and frames.player and frames.player:IsShown() or false)
        if buffRow:IsShown() then
            FillRow(buffRow, buffIcons, "player", Pick("player", "HELPFUL", "HARMFUL"), false)
        end
    end
    UpdateTargetAuras()
end

-- THREAT (Dec 21; user picked C of mock/threat_rims.py, "Everything stays
-- solid"): the rim of your crest (your pet's, your party's) shows where you
-- stand with your target's attention, and the target's gem gives your %.
-- The game's threat levels: 0 low, 1 you've out-threatened the one it's
-- hitting (its next swing may be at you), 2 it's on you but someone else
-- has more threat, 3 it's on you and you have the most.
--   safe          0 under 80% of what pulls it      dark rim
--   close         0, 80% or more                     slow amber pulse
--   pull          1                                  fast amber-to-red pulse
--   pulled        just got to 2 or 3                 one bright red flash
--   aggro         3                                  solid red
--   losing        2                                  fast dark-red pulse
--   lost          just dropped from 2 or 3           one blue flash
-- If the game hides the level (secret), curves turn it straight into the
-- layers' alphas: no "close" (no %), and no flashes (no way to compare).
THR.WARN_PERCENT = 80
THR.FLASH_PULLED, THR.FLASH_LOST = 0.6, 0.5

-- Step curves: hidden ("secret") values can't be compared by addons, but a
-- curve can turn one into an alpha that the game applies directly.
local function Step(points)
    if not (C_CurveUtil and C_CurveUtil.CreateCurve) then return nil end
    local ok, c = pcall(C_CurveUtil.CreateCurve)
    if not ok or not c then return nil end
    for _, p in ipairs(points) do c:AddPoint(p[1], p[2]) end
    return c
end
local CURVES                -- built on first use (after the game is ready)
local function Curves()
    if CURVES == nil and C_CurveUtil and C_CurveUtil.CreateCurve then
        CURVES = {
            happy   = { Step({ { 1, 1 }, { 1.5, 1 }, { 1.51, 0 }, { 3, 0 } }),                          -- unhappy
                        Step({ { 1, 0 }, { 1.5, 0 }, { 1.51, 1 }, { 2.5, 1 }, { 2.51, 0 }, { 3, 0 } }), -- content
                        Step({ { 1, 0 }, { 2.5, 0 }, { 2.51, 1 }, { 3, 1 } }) },                        -- happy
        }
    end
    return CURVES
end
local lastGlowError
-- Set a texture's alpha from a number, or from a hidden value through a curve.
local function SetLayer(t, value, curve, plain)
    if not IsSecret(value) then t:SetAlpha(plain); return end
    if not curve then t:SetAlpha(0); return end
    local ok, err = pcall(function() t:SetAlpha(curve:Evaluate(value)) end)
    if not ok then t:SetAlpha(0); lastGlowError = tostring(err) end
end

local function Threat(f)
    if f.unit == "targettarget" then return nil end
    if f.unit == "target" then return THR.TargetThreat() end     -- your threat on it: level and %
    if not UnitThreatSituation or not UnitExists(f.unit) then return nil end
    local ok, st
    if f.unit == "pet" then ok, st = pcall(UnitThreatSituation, "pet")
    elseif IsParty(f.unit) then ok, st = pcall(UnitThreatSituation, f.unit)
    else ok, st = pcall(UnitThreatSituation, "player") end
    if not ok then return nil end
    return st
end
-- Your threat on your target: the level and the % of what would pull it
-- (either may be hidden, or nil when it doesn't know you).
function THR.TargetThreat()
    if not UnitDetailedThreatSituation or not UnitExists("target") then return nil end
    local ok, _, st, pct = pcall(UnitDetailedThreatSituation, "player", "target")
    if not ok then return nil end
    return st, pct
end
AetherFrames_TargetThreat = function() return THR.TargetThreat() end   -- for tests

-- The state from a plain (not hidden) level and %.
function THR.ThreatState(st, pct)
    if st == nil then return "none" end
    if st >= 3 then return "aggro" end
    if st == 2 then return "losing" end
    if st == 1 then return "pull" end
    if pct ~= nil and not IsSecret(pct) and pct >= THR.WARN_PERCENT then return "close" end
    return "safe"
end
AetherFrames_ThreatState = THR.ThreatState
THR.HELD = { aggro = true, losing = true }

-- The look of a state at time t (since the state began, for flashes):
-- amber, red and blue alphas, the red's brightness toward white, and the
-- halo's alpha and color.
function THR.Mix(a, b, k) return { a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k } end
function THR.Look(state, clock, flashAge, lostAge)
    local slow = 0.5 + 0.5 * math.sin(clock * 2 * math.pi / 1.6)
    local fast = 0.5 + 0.5 * math.sin(clock * 2 * math.pi / 0.5)
    local L = { amber = 0, red = 0, blue = 0, white = 0, halo = 0, haloColor = THR.RED }
    if state == "close" then L.amber = 0.25 + 0.55 * slow; L.halo = 0.4 * slow; L.haloColor = THR.AMBER
    elseif state == "pull" then L.amber = 1 - fast; L.red = fast; L.halo = 0.8 * fast; L.haloColor = THR.Mix(THR.AMBER, THR.RED, fast)
    elseif state == "aggro" then L.red = 1; L.halo = 0.15
    elseif state == "losing" then L.red = 0.35 + 0.65 * fast; L.halo = 0.7 * fast end
    if flashAge and flashAge < THR.FLASH_PULLED then           -- just pulled: one bright flash
        local k = 1 - flashAge / THR.FLASH_PULLED
        L.red = math.max(L.red, 1); L.white = k * 0.8; L.halo = math.max(L.halo, k); L.haloColor = THR.RED
    end
    if lostAge and lostAge < THR.FLASH_LOST then                -- just lost it: one blue flash
        local k = 1 - lostAge / THR.FLASH_LOST
        L.blue = k; L.halo = math.max(L.halo, k); L.haloColor = BLUE
    end
    return L
end
AetherFrames_ThreatLook = THR.Look

-- Curves for a hidden level: amber on at 1 (pulsing), red at 2 (pulsing) and 3 (solid).
THR.hidCurves = {}
function THR.HidCurve(key, points)
    if not (C_CurveUtil and C_CurveUtil.CreateCurve) then return nil end
    local c = THR.hidCurves[key]
    if not c then
        local ok, made = pcall(C_CurveUtil.CreateCurve)
        if not ok or not made then return nil end
        c = made; THR.hidCurves[key] = c
    end
    c:ClearPoints()
    for _, p in ipairs(points) do c:AddPoint(p[1], p[2]) end
    return c
end
function THR.SetHidden(t, st, key, points)
    local c = THR.HidCurve(key, points)
    if not c then t:SetAlpha(0); return end
    local ok, err = pcall(function() t:SetAlpha(c:Evaluate(st)) end)
    if not ok then t:SetAlpha(0); lastGlowError = tostring(err) end
end


-- A flipbook pair: frame A solid at its weight, the next frame B over it
-- fading in, so the loop runs smoothly (16 frames, 4 x 4 cells).
function THR.Flip(pair, period, clock)
    local pos = (clock / period % 1) * 16
    local f0 = math.floor(pos); local fr = pos - f0
    local f1 = (f0 + 1) % 16
    local a, b = pair[1], pair[2]
    if pair.cell ~= f0 then                       -- the cells change about 10 times a second, not every frame
        pair.cell = f0
        a:SetTexCoord((f0 % 4) / 4, (f0 % 4 + 1) / 4, math.floor(f0 / 4) / 4, (math.floor(f0 / 4) + 1) / 4)
        b:SetTexCoord((f1 % 4) / 4, (f1 % 4 + 1) / 4, math.floor(f1 / 4) / 4, (math.floor(f1 / 4) + 1) / 4)
    end
    return fr
end
AetherFrames_Flip = THR.Flip     -- for tests
function THR.SetPair(pair, w, fr)
    if w == 0 and pair.w == 0 then return end     -- off and already off
    pair.w = w
    pair[1]:SetAlpha(w); pair[2]:SetAlpha(w * fr)
end
-- Paint the ring for a plain state: water underneath, amber and fire over it.
function THR.PaintRing(f, L)
    local t = f.tring
    local frW = THR.Flip(t.water, THR.WATER_LOOP, THR.Clock())
    local frA = (L.amber > 0 or t.amber.w ~= 0) and THR.Flip(t.amber, THR.AMBER_LOOP, THR.Clock()) or 0   -- an unlit layer needs no flipping
    local fireW = math.min(1, L.red + 0.3 * (L.white or 0))
    local frF = (fireW > 0 or t.fire.w ~= 0) and THR.Flip(t.fire, THR.FIRE_LOOP, THR.Clock()) or 0
    THR.SetPair(t.water, 1, frW)
    THR.SetPair(t.amber, L.amber, frA)
    local w = L.white or 0                     -- just pulled: the fire flares white-hot
    if t.fire.white ~= w then
        t.fire.white = w
        for _, x in ipairs(t.fire) do x:SetVertexColor(1, 1 - 0.1 * w, 1 - 0.15 * w, 1) end
    end
    THR.SetPair(t.fire, fireW, frF)
    local c = L.haloColor
    f.threatHalo:SetVertexColor(c[1], c[2], c[3], 1)
    f.threatHalo:SetAlpha(L.halo)
end

local glowClock, modeTick = 0, 0
THR.Clock = function() return glowClock end
-- The rares' star, blood to burning and back: 0 to 1 over STAR_LOOP seconds.
function THR.StarGlow(clock)
    return (0.5 - 0.5 * math.cos(2 * math.pi * (clock % THR.STAR_LOOP) / THR.STAR_LOOP)) ^ 1.25
end
local function UpdateThreat(dt)
    glowClock = glowClock + dt
    local now = GetTime()
    modeTick = modeTick + dt
    local recheck = modeTick >= 0.1
    if recheck then modeTick = 0 end
    local on = db.threat ~= false
    for _, f in pairs(frames) do
        if f:IsShown() and f.tring then
            if recheck then
                local st, pct
                if on then st, pct = Threat(f) end
                if f.unit ~= "target" then pct = nil end
                if f.unit == "player" and not IsSecret(st) and st == 0 then
                    local _, p = THR.TargetThreat()
                    pct = p
                end
                f.threatLevel = st
                if IsSecret(st) then
                    f.threatState = "hidden"
                else
                    local new = THR.ThreatState(st, pct)
                    local old = f.threatState
                    if THR.HELD[new] and not THR.HELD[old or ""] and old ~= "hidden" then f.pulledAt = now end
                    if THR.HELD[old or ""] and not THR.HELD[new] then f.lostAt = now end
                    f.threatState = new
                end
            end
            local state = f.threatState
            if state == "hidden" then
                -- the level is hidden: curves turn it into the layers' strengths
                local t = f.tring
                local frW = THR.Flip(t.water, THR.WATER_LOOP, glowClock)
                local frA = THR.Flip(t.amber, THR.AMBER_LOOP, glowClock)
                local frF = THR.Flip(t.fire, THR.FIRE_LOOP, glowClock)
                THR.SetPair(t.water, 1, frW)
                local fast = 0.5 + 0.5 * math.sin(glowClock * 2 * math.pi / 0.5)
                local amb = { { 0, 0 }, { 0.5, 0 }, { 0.51, 1 - fast }, { 1.5, 1 - fast }, { 1.51, 0 }, { 3, 0 } }
                local red = { { 0, 0 }, { 0.5, 0 }, { 0.51, fast }, { 1.5, fast }, { 1.51, 0.35 + 0.65 * fast }, { 2.5, 0.35 + 0.65 * fast }, { 2.51, 1 }, { 3, 1 } }
                local function Scaled(pts, k) local o = {} for n, p in ipairs(pts) do o[n] = { p[1], p[2] * k } end return o end
                THR.SetHidden(t.amber[1], f.threatLevel, "amberA", amb); THR.SetHidden(t.amber[2], f.threatLevel, "amberB", Scaled(amb, frA))
                THR.SetHidden(t.fire[1], f.threatLevel, "fireA", red); THR.SetHidden(t.fire[2], f.threatLevel, "fireB", Scaled(red, frF))
                for _, x in ipairs(t.fire) do x:SetVertexColor(1, 1, 1, 1) end
                t.fire.white = 0; t.amber.w = nil; t.fire.w = nil     -- set directly here: PaintRing's skips must not trust them
                f.threatHalo:SetAlpha(0)
            else
                THR.PaintRing(f, THR.Look(state, glowClock, f.pulledAt and (now - f.pulledAt), f.lostAt and (now - f.lostAt)))
            end
        end
    end
    for _, u in ipairs(THR.MARKED) do
        local f = frames[u]
        if f and f:IsShown() and f.marks.glow:IsShown() then f.marks.glow:SetAlpha(THR.StarGlow(glowClock)) end
    end
    -- the target's threat hex: your % on it, filled in the state's color
    local tf = frames.target
    local gm = tf and tf.threatGem
    if gm then
        local st, pct
        if on and tf:IsShown() then st, pct = THR.TargetThreat() end
        if st == nil and pct == nil then
            if gm:IsShown() then gm:Hide() end
        else
            gm:Show()
            local L
            if IsSecret(st) then
                L = THR.Look("aggro", glowClock)        -- can't tell the level: the color of "on you" is the safe side
                THR.SetHidden(gm.halo, st, "gemHalo", { { 0, 0 }, { 1.5, 0 }, { 1.51, 0.5 }, { 3, 0.5 } })
            else
                local state = THR.ThreatState(st, pct)
                L = THR.Look(state, glowClock)
                gm.halo:SetAlpha(L.halo * 0.6)
            end
            local red = not IsSecret(st) and L.red > 0 and L.red >= L.amber
            local c = IsSecret(st) and { 0.47, 0.51, 0.59 }          -- level hidden: a neutral hex, the halo says "on you"
                or (red and THR.RED) or ((L.amber > 0) and THR.AMBER) or { 0.47, 0.51, 0.59 }
            gm.halo:SetVertexColor(c[1], c[2], c[3], 1)
            if not IsSecret(st) then gm.halo:SetAlpha(0) end         -- the fill says it now; the halo only for a hidden level
            if pct == nil or IsSecret(pct) then
                gm.text:SetText("")
                THR.HexFill(gm, 1, red and "blood" or c)              -- the % is hidden: a full hex in the state's color
            else
                local p = math.floor(pct + 0.5)
                gm.text:SetText(tostring(p))
                gm.text:SetFontObject(p >= 100 and BADGE_FONT_SM or BADGE_FONT)
                THR.HexFill(gm, p / 100, red and "blood" or c)
            end
        end
    end
end

-- ==========================================
-- HITS
-- ==========================================
-- UNIT_COMBAT (still open to addons under the 12.0 restrictions) says when
-- you, your pet or a party member takes a hit (WOUND; misses, dodges and
-- the like don't count). The crest's halo flashes red:
-- full red for 0.1 s, then fading out over 0.25 s. (The first try,
-- 0.3 s easing out, showed real red for only about 0.1 s in game.) With db.hitNumbers the damage floats up over the portrait
-- (the amount may be hidden from addons; the game still shows it).
local HIT_HOLD, HIT_FADE, HIT_TEXT = 0.1, 0.25, 0.8
local function OnHit(f, action, flag, amount)
    if not f or not f.hitGlow then return end
    if not IsSecret(action) and action ~= "WOUND" then return end
    local now = GetTime()
    if db.hitGlow ~= false then f.hitAt = now end
    if db.hitNumbers then
        local n = f.hitNumber
        local crit = not IsSecret(flag) and flag == "CRITICAL"
        n:SetFontObject(crit and HIT_FONT_CRIT or (f.spec.S > 60 and HIT_FONT or HIT_FONT_SM))
        if not (amount ~= nil and pcall(n.SetText, n, amount)) then n:SetText("") end
        f.hitTextAt = now
    end
end
local function UpdateHits()
    local now = GetTime()
    for _, f in pairs(frames) do
        if f.hitAt then
            local u = (now - f.hitAt - HIT_HOLD) / HIT_FADE
            if u >= 1 then f.hitAt = nil; f.hitGlow:SetAlpha(0)
            else
                local k = u <= 0 and 1 or (1 - u * u)    -- hold, then fade (quicker at the end)
                f.hitGlow:SetAlpha(k)
            end
        end
        if f.hitTextAt then
            local t = (now - f.hitTextAt) / HIT_TEXT
            local n = f.hitNumber
            if t >= 1 then f.hitTextAt = nil; n:SetAlpha(0)
            else
                n:ClearAllPoints()
                n:SetPoint("CENTER", f, "TOPLEFT", f.mirror and (f.w - f.cx) or f.cx, -(f.hitNumberY - 12 * t))
                n:SetAlpha(t < 0.5 and 1 or (1 - t) * 2)
            end
        end
    end
end

local function UpdateTimers()
    local now = GetTime()
    for _, list in ipairs({ buffIcons, targetIcons }) do
        for _, b in ipairs(list) do
            if b:IsShown() and b.duration then
                b.timer:SetText(FormatTime(math.max(0, b.expires - now)))
            end
        end
    end
end

-- Your pet's happiness (1 unhappy, 2 content, 3 happy). WoW Forever has it
-- under C_PetInfo; the old GetPetHappiness is the fallback.
local function PetHappiness()
    for _, fn in ipairs({ C_PetInfo and C_PetInfo.GetPetHappiness or false, GetPetHappiness or false }) do
        if fn then
            local ok, v = pcall(fn)
            if ok and v ~= nil then return v end
        end
    end
    return nil
end

local function UpdateHappiness()
    local pet = frames.pet
    local b = pet and pet.happyMedal
    if not b or not b.layers then return end
    local h = UnitExists("pet") and PetHappiness() or nil
    if not IsSecret(h) and (h == nil or h < 1) then b:Hide(); return end
    local C = Curves() or { happy = {} }
    for i, layer in ipairs(b.layers) do
        for _, t in ipairs(layer) do SetLayer(t, h, C.happy[i], (not IsSecret(h) and h == i) and 1 or 0) end
    end
    b:Show()
end

-- ==========================================
-- POSITIONS
-- ==========================================
local function SavePos(f, key)
    local l, t = f:GetLeft(), f:GetTop()
    if not l then return end
    db.pos = db.pos or {}
    db.pos[key] = { l, t }
end

local function PlaceFrames()
    if InCombatLockdown() then return end
    local p, pet, tgt = frames.player, frames.pet, frames.target
    local s = db.scale or 1
    for _, f in pairs(frames) do f:SetScale(s) end
    p:ClearAllPoints()
    local pos = db.pos and db.pos.player
    if pos then p:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", pos[1], pos[2])
    else p:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 20, -20) end
    tgt:ClearAllPoints()
    pos = db.pos and db.pos.target
    if pos then tgt:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", pos[1], pos[2])
    else tgt:SetPoint("TOPLEFT", p, "TOPRIGHT", 40, 0) end
    -- Pet: below the row under your capsule (hawk timers, or your buffs if
    -- you show them there), unless you've moved it yourself.
    local buffH = 24 + 14 + 11
    pet:ClearAllPoints()
    pos = db.pos and db.pos.pet
    if pos then pet:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", pos[1], pos[2])
    else pet:SetPoint("TOPLEFT", p, "TOPLEFT", 40, -(p.capBottom + 11 + buffH - pet.capTop)) end
    buffRow:ClearAllPoints()
    buffRow:SetPoint("TOPLEFT", p, "TOPLEFT", p.cx + 66, -(p.capBottom + AURA_GAP))
    -- The target's row mirrors yours: under its capsule, ending at its ring.
    targetRow:ClearAllPoints()
    targetRow:SetPoint("TOPRIGHT", tgt, "TOPLEFT", tgt.w - (tgt.cx + 66), -(tgt.capBottom + AURA_GAP))
    if buffCont then
        buffCont:ClearAllPoints()
        buffCont:SetPoint("TOPLEFT", p, "TOPLEFT", p.cx + 66, -(p.capBottom + AURA_GAP))
    end
    if targetCont then
        targetCont:ClearAllPoints()
        targetCont:SetPoint("TOPRIGHT", tgt, "TOPLEFT", tgt.w - (tgt.cx + 66), -(tgt.capBottom + AURA_GAP))
    end
    -- Target of target: small, mirrored, below the target's aura row (on the
    -- ring side), unless you've moved it yourself.
    local tot = frames.targettarget
    if tot then
        tot:ClearAllPoints()
        pos = db.pos and db.pos.tot
        if pos then tot:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", pos[1], pos[2])
        else tot:SetPoint("TOPRIGHT", tgt, "TOPRIGHT", -40, -(tgt.capBottom + 11 + buffH - tot.capTop)) end
    end
    -- Party: four frames stacked, moved together by the first one.
    local p1 = frames.party1
    if p1 then
        p1:ClearAllPoints()
        pos = db.pos and db.pos.party
        if pos then p1:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", pos[1], pos[2])
        else p1:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 20, -300) end
        for i = 2, 4 do
            local f, prev = frames["party" .. i], frames["party" .. (i - 1)]
            f:ClearAllPoints()
            f:SetPoint("TOPLEFT", prev, "TOPLEFT", 0, -(prev.h + 12))
        end
    end
end

-- Center: your frame and your target's side by side in the middle of the
-- screen, mirrored, with your pet under yours and the target of target under
-- the target's. The inner capsule ends line up (your frame and your pet's on
-- the right, the target's and its target's on the left), each row's tops
-- match, and the lines land on whole screen pixels. The height of your frame
-- stays where it is, so: drag your frame to the height you like, then Center.
-- Rounding to whole screen pixels, in the frames' own units (no rounding if
-- the game won't say the screen size), and the screen's width in those units.
local function PixelGrid()
    local e = frames.player:GetEffectiveScale()
    local screenW = UIParent:GetWidth() * UIParent:GetEffectiveScale() / e
    local px
    if GetPhysicalScreenSize then
        local ok, _, h = pcall(GetPhysicalScreenSize)
        if ok and type(h) == "number" and h > 0 then px = 768 / (h * e) end
    end
    return function(v) return px and math.floor(v / px + 0.5) * px or v end, screenW
end

local CENTER_GAP  = 61    -- between your capsule and the target's (frame units)
local CENTER_DROP = 120   -- from the top of your frame to the top of your pet's
local function CenterFrames()
    if InCombatLockdown() then return false, "Frames can't be moved in combat." end
    local p, pet, tot = frames.player, frames.pet, frames.targettarget
    if not p then return false, "Frames aren't on." end
    PlaceFrames()                                -- so the scale is current
    local Snap, screenW = PixelGrid()
    local top = p:GetTop() or (db.pos and db.pos.player and db.pos.player[2])
    if not top then return false, "Couldn't find your frame." end
    local gap = Snap(CENTER_GAP)
    local inR = Snap(screenW / 2 - gap / 2)      -- right end of your capsule
    local inL = inR + gap                        -- left end of the target's
    local rowTop = Snap(top)
    local subTop = Snap(rowTop - CENTER_DROP)
    db.pos = db.pos or {}
    db.pos.player = { inR - p.w, rowTop }
    db.pos.target = { inL, rowTop }
    db.pos.pet    = { inR - pet.w, subTop }
    if tot then db.pos.tot = { inL, subTop } end
    PlaceFrames()
    return true
end

-- Line Up: after you move frames, tidy them without undoing your layout.
-- Your frame stays put (rounded to the nearest screen pixel); the target
-- levels with it; your pet's capsule end lines up under yours and the target
-- of target's under the target's, with those two level. Only frames already
-- close (within LINE_NEAR units) are pulled in, so a frame you parked
-- somewhere else stays there. center: then slide the lined-up group sideways
-- into the middle of the screen, keeping its shape.
local LINE_NEAR = 20
local function LineUp(center)
    if InCombatLockdown() then return false, "Frames can't be moved in combat." end
    local p, tgt, pet, tot = frames.player, frames.target, frames.pet, frames.targettarget
    if not p then return false, "Frames aren't on." end
    PlaceFrames()
    local Snap, screenW = PixelGrid()
    local function Spot(f)
        if not f then return nil end
        local l, t = f:GetLeft(), f:GetTop()
        if l and t then return { l = l, t = t, w = f.w } end
    end
    local function Near(a, b) return math.abs(a - b) <= LINE_NEAR end
    local P, T, Pe, To = Spot(p), Spot(tgt), Spot(pet), Spot(tot)
    if not P then return false, "Couldn't find your frame." end
    -- Inner ends: the right end for your frame and your pet's, the left end
    -- for the target's and the target of target's (they're mirrored).
    local pr = Snap(P.l + P.w); P.l, P.t = pr - P.w, Snap(P.t)
    local group = { P }
    if T then
        T.l = Snap(T.l)
        T.t = Near(T.t, P.t) and P.t or Snap(T.t)
        group[#group + 1] = T
    end
    if Pe then
        Pe.t = Snap(Pe.t)
        if Near(Pe.l + Pe.w, pr) then Pe.l = pr - Pe.w; group[#group + 1] = Pe
        else Pe.l = Snap(Pe.l + Pe.w) - Pe.w end
    end
    if To then
        if T and Near(To.l, T.l) then To.l = T.l; group[#group + 1] = To else To.l = Snap(To.l) end
        if Pe and Near(To.t, Pe.t) then To.t = Pe.t else To.t = Snap(To.t) end
    end
    if center then
        -- your frame and the target's, centered as a pair
        local l, r = P.l, P.l + P.w
        if T then l, r = math.min(l, T.l), math.max(r, T.l + T.w) end
        local shift = Snap(screenW / 2 - (l + r) / 2)
        for _, s in ipairs(group) do s.l = s.l + shift end
    end
    db.pos = db.pos or {}
    db.pos.player = { P.l, P.t }
    if T then db.pos.target = { T.l, T.t } end
    if Pe then db.pos.pet = { Pe.l, Pe.t } end
    if To then db.pos.tot = { To.l, To.t } end
    PlaceFrames()
    return true
end

-- The Aether look for the question box: buttons and window trim, as in the
-- other Aether addons.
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

-- Aether window trim: a double blue frame with a soft halo, gold corner
-- brackets, a title strip with a gold underline, and a small gold gem at the
-- top center. Plain colored textures only. titleHeight 0 = no title strip.
local AetherDecorate = AetherHub_Decorate or function() end   -- the one Aether window frame (AetherHub)


-- "Line up your frames?" Asked when you finish moving, if a frame moved.
-- Our own small box, not WoW's shared popups (an addon using those can get
-- Blizzard's own protected popups blocked). Escape = Keep As Is.
local lineBox
local function AskLineUp()
    if not lineBox then
        local f = CreateFrame("Frame", "AetherFramesLineUp", UIParent, "BackdropTemplate")
        f:SetSize(384, 104)
        f:SetPoint("CENTER", UIParent, "CENTER", 0, 140)
        f:SetFrameStrata("FULLSCREEN_DIALOG")
        f:EnableMouse(true)
        f:Hide()
        if f.SetBackdrop then
            f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
            f:SetBackdropColor(0.05, 0.05, 0.08, 0.95)
            f:SetBackdropBorderColor(0.3, 0.7, 1, 0.8)
        end
        AetherDecorate(f, 0)
        local q = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        q:SetPoint("TOP", f, "TOP", 0, -14)
        q:SetText("Line up your frames?")
        local note = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        note:SetPoint("TOPLEFT", 14, -34); note:SetPoint("TOPRIGHT", -14, -34)
        note:SetJustifyH("CENTER")
        note:SetTextColor(0.75, 0.75, 0.75)
        note:SetText("Levels the rows and lines up the inner ends. Keep As Is leaves them exactly where you put them.")
        local function Go(center)
            local ok, why = LineUp(center)
            if not ok then Print(why); return end         -- stays open (in combat: try again after)
            f:Hide()
            Print(center and "Frames lined up and centered." or "Frames lined up.")
        end
        local defs = { { "Line Up", 96, function() Go(false) end },
                       { "Line Up and Center", 140, function() Go(true) end },
                       { "Keep As Is", 96, function() f:Hide() end } }
        local total = 0
        for _, d in ipairs(defs) do total = total + d[2] end
        total = total + 8 * (#defs - 1)
        local x = -total / 2
        for _, d in ipairs(defs) do
            local b = AetherButton(f)
            b:SetSize(d[2], 22)
            b:SetPoint("BOTTOMLEFT", f, "BOTTOM", x, 12)
            b:SetText(d[1])
            b:SetScript("OnClick", d[3])
            x = x + d[2] + 8
        end
        if UISpecialFrames then table.insert(UISpecialFrames, "AetherFramesLineUp") end
        lineBox = f
    end
    lineBox:Show()
end

-- Blizzard's totem strip (it shows Summon Hawk's hawks, and totems and other
-- temporary helpers, each with its time left) lives inside Blizzard's player
-- frame, which is hidden. Move it under your crest instead. It stays
-- Blizzard's own, so its timers, tooltips and right-click dismiss all work.
local totemHooked, placingTotems = false, false
local function AttachTotems()
    local tf, p = _G.TotemFrame, frames.player
    if not tf or not p or (tf.IsForbidden and tf:IsForbidden()) then return end
    if InCombatLockdown() then return end
    placingTotems = true
    tf.ignoreFramePositionManager = true      -- keep Blizzard's layout from taking it back
    pcall(function()
        if tf:GetParent() ~= p then tf:SetParent(p) end
        tf:ClearAllPoints()
        tf:SetPoint("TOPLEFT", p, "TOPLEFT", p.cx + 56, -(p.capBottom + AURA_GAP - 3))
    end)
    placingTotems = false
    if not totemHooked then
        totemHooked = true
        local function Back() if not placingTotems then C_Timer.After(0, AttachTotems) end end
        hooksecurefunc(tf, "SetParent", Back)
        hooksecurefunc(tf, "SetPoint", Back)
    end
end

-- Default spots: where Blizzard's frames were, the first time.
local function RememberBlizzardSpots()
    if db.pos then return end
    db.pos = {}
    local pf, tf = _G.PlayerFrame, _G.TargetFrame
    if pf and pf:GetLeft() then db.pos.player = { pf:GetLeft(), pf:GetTop() } end
    if tf and tf:GetLeft() then db.pos.target = { tf:GetLeft(), tf:GetTop() } end
end

-- ==========================================
-- HIDE BLIZZARD'S FRAMES
-- ==========================================
local hiddenParent = CreateFrame("Frame")
hiddenParent:Hide()
local function HideBlizzard()
    if InCombatLockdown() then return end
    for _, n in ipairs({ "PlayerFrame", "PetFrame", "TargetFrame" }) do
        local f = _G[n]
        if f and not f:IsForbidden() then
            pcall(f.UnregisterAllEvents, f)
            pcall(f.Hide, f)
            pcall(f.SetParent, f, hiddenParent)
        end
    end
    if db.party then
        local function Off(f)
            if not f or (f.IsForbidden and f:IsForbidden()) then return end
            pcall(f.UnregisterAllEvents, f); pcall(f.Hide, f); pcall(f.SetParent, f, hiddenParent)
        end
        local pf = _G.PartyFrame
        if pf and not (pf.IsForbidden and pf:IsForbidden()) then
            -- first time: start where Blizzard's party frames were
            if db.pos and not db.pos.party and pf:GetLeft() then db.pos.party = { pf:GetLeft(), pf:GetTop() } end
            if pf.PartyMemberFramePool then
                pcall(function() for m in pf.PartyMemberFramePool:EnumerateActive() do m:UnregisterAllEvents() end end)
            end
            Off(pf)
        end
        Off(_G.CompactPartyFrame)
        for i = 1, 4 do Off(_G["PartyMemberFrame" .. i]) end
    end
end

-- ==========================================
-- CAST STRIP: SMOKE OVER YOUR FRAME AND YOUR TARGET'S
-- ==========================================
-- Dec 17 (user 11:17-12:15, go 12:15; look: the last
-- mock/castbar_smoke_speeds.py): smoke replaces the flame. At the start a
-- puff bursts out at the crest end, then the wind blows it along the strip
-- as a cloud in the spell's color; its top and bottom drift off and fade
-- while its middle carries on at the head, stretching into wispy strands
-- behind it, down to a single strand at the crest end. Every timing of the
-- cloud scales with the cast's length (a slow cast's cloud blooms slowly).
-- A finished cast's cloud billows open and fades. Interrupts are unchanged.
-- Art: tools/gen_cast_art.py (cast_puff, cast_cloud: 4 x 4 flipbooks, the
-- frames cross-faded; cast_wisps1/2, cast_few, cast_streak, cast_strand).
--
-- Before Dec 17, a flame:
-- User Dec 15 14:45-16:09: "a glowing yellow strip ... right above the
-- character name", then "more of a flame", "thinner and more wispy", "the dark
-- wispy background", "flames shoot up and down a bit away from the bar",
-- "colored by type" (look: mock/castbar_wispy.py comet_flare; art:
-- tools/gen_cast_art.py). Rides 3 units above the capsule; fills from the
-- crest outward (channels burn back toward it); the target's is mirrored.
--
-- WoW Forever hides cast timings from addons in combat, so the strip is a
-- status bar the game drives itself where it must (a sealed cast timer), and
-- every smoke layer hangs off the bar's fill: its edge is the head, masks
-- show the smoke only up to it. Nothing reads the hidden numbers.
local Cast = {}   -- (in its own block: the file is near Lua's 200-local limit)
do
local CAST_X0, CAST_PAD, CAST_H = 27.6, 12, 13   -- start from the crest's center; gap at the far end; height
local CAST_TILE = 64                              -- UI units one tile of the wrapping art covers
-- The game's own spell-type colors (COMBATLOG_DEFAULT_COLORS.schoolColoring,
-- read in the user's WoW Forever client Dec 15 16:02), physical in Aether gold.
local SCHOOL_COLOR = {
    physical = { 1.00, 0.69, 0.00 }, holy = { 1.00, 0.90, 0.50 }, fire = { 1.00, 0.50, 0.00 },
    nature = { 0.30, 1.00, 0.30 }, frost = { 0.50, 1.00, 1.00 }, shadow = { 0.50, 0.50, 1.00 },
    arcane = { 1.00, 0.50, 1.00 },
}
local CAST_RED = { 0.85, 0.16, 0.12 }
-- Spells whose effect looks unlike their type (user Dec 15 15:54: "Drain life is green").
local SPELL_COLOR = { ["Drain Life"] = SCHOOL_COLOR.nature }
-- The combat log (and its spell types) is closed to addons here, so the types
-- come from this list of cast and channeled spells; anything else burns gold.
local SPELL_SCHOOL = {}
for school, names in pairs({
    fire = { "Fireball", "Pyroblast", "Flamestrike", "Scorch", "Immolate", "Searing Pain", "Soul Fire",
        "Rain of Fire", "Hellfire", "Incinerate", "Inferno" },
    frost = { "Frostbolt", "Blizzard", "Frostfire Bolt" },
    arcane = { "Hearthstone", "Arcane Missiles", "Polymorph", "Evocation", "Conjure Water", "Conjure Food", "Conjure Mana Agate",
        "Conjure Mana Jade", "Conjure Mana Citrine", "Conjure Mana Ruby", "Ritual of Refreshment", "Starfire",
        "Volley", "Mana Burn", "Arcane Blast" },
    shadow = { "Shadow Bolt", "Drain Life", "Drain Soul", "Drain Mana", "Health Funnel", "Fear", "Howl of Terror",
        "Banish", "Enslave Demon", "Summon Imp", "Summon Voidwalker", "Summon Succubus", "Summon Felhunter",
        "Summon Felsteed", "Summon Dreadsteed", "Ritual of Summoning", "Ritual of Doom", "Eye of Kilrogg",
        "Corruption", "Mind Blast", "Mind Flay", "Mind Control", "Mind Soothe", "Mind Vision" },
    nature = { "Wrath", "Entangling Roots", "Healing Touch", "Regrowth", "Rebirth", "Tranquility", "Hurricane",
        "Hibernate", "Soothe Animal", "Lightning Bolt", "Chain Lightning", "Healing Wave", "Lesser Healing Wave",
        "Chain Heal", "Ancestral Spirit", "Far Sight", "Ghost Wolf", "Astral Recall", "Scare Beast", "Revive Pet",
        "Mend Pet", "Eyes of the Beast", "Tame Beast" },
    holy = { "Smite", "Holy Fire", "Heal", "Lesser Heal", "Greater Heal", "Flash Heal", "Prayer of Healing",
        "Resurrection", "Holy Light", "Flash of Light", "Redemption", "Hammer of Wrath", "Turn Undead",
        "Shackle Undead" },
}) do for _, n in ipairs(names) do SPELL_SCHOOL[n] = school end end

-- The flame's color for a spell (by name; a hidden name, or one not listed: gold).
local function CastColor(name)
    local c
    pcall(function()
        if type(name) ~= "string" then return end
        c = SPELL_COLOR[name]
        if c then return end
        local school = SPELL_SCHOOL[name]
        if not school and (name:find("^Teleport: ") or name:find("^Portal: ") or name:find("^Conjure ")) then school = "arcane" end
        if not school and name:find("^Tame ") then school = "nature" end   -- quest taming ("Tame Strigid Screecher", user Dec 15 16:32)
        c = SCHOOL_COLOR[school or "physical"]
    end)
    return c or SCHOOL_COLOR.physical
end
local function Lighter(c, k) return c[1] + (1 - c[1]) * k, c[2] + (1 - c[2]) * k, c[3] + (1 - c[3]) * k end

local CAST_TIMER_ELAPSED = Enum and Enum.StatusBarTimerDirection and Enum.StatusBarTimerDirection.ElapsedTime
local CAST_TIMER_REMAINING = Enum and Enum.StatusBarTimerDirection and Enum.StatusBarTimerDirection.RemainingTime
local CAST_TIMER_SMOOTH = Enum and Enum.StatusBarInterpolation and Enum.StatusBarInterpolation.Immediate
local function Readable(v) return v ~= nil and not IsSecret(v) end

local CAST_FONT = BadgeFont("AetherFramesCastFont", 10)
local CAST_TEXT = { 1.00, 0.84, 0.47 }                      -- soft gold
local castStrips = {}
AetherFrames_CastStrips = castStrips   -- (tests)
local CastRedShow

local function CastTint(s, c)
    s.color = c
    local r, g, b = c[1], c[2], c[3]
    -- each smoke shape is drawn twice: the smoke itself in a deeper shade of
    -- the color (normal) and a soft light in a paler one (added). The Glow
    -- cloud's are paler and fainter than the trail's (user Dec 17 13:32)
    local shades = { trail = { 0.8, 0.4 }, cloud = { 0.85, 0.32 }, rush = { 0.85, 0.5 }, leave = { 0.75, 0.4 } }
    for kind, sh in pairs(shades) do
        for _, t in ipairs(s.N[kind]) do t:SetVertexColor(r * sh[1], g * sh[1], b * sh[1], 1) end
        for _, t in ipairs(s.A[kind]) do t:SetVertexColor(Lighter(c, sh[2])) end
    end
    for _, t in ipairs(s.debris) do t:SetVertexColor(Lighter(c, 0.3)) end
    s.flashT:SetVertexColor(Lighter(c, 0.7))
    s.edgeT:SetVertexColor(Lighter(c, 0.3))
    s.strandT:SetVertexColor(Lighter(c, 0.35))
end

-- An interrupt: a red flame spreads both ways from the middle of the burned
-- part, only as far as the cast got, billowing, then glooms to embers and
-- smoke (user Dec 15 18:10, "B, billowy" of mock/castbar_interrupt2.py).
-- The billows are 8 round puffs, not a band: a band was cut to a box (user
-- 18:23 clip, "rectangular lines around the interrupt flames. we need the
-- billowing to go past the frame"); B of mock/castbar_interrupt4.py.
-- CR: spread time, gloom time, and the red going dark.
-- The smoke (user Dec 17; mock/castbar_smoke_speeds.py). Seconds are for a
-- 3 s cast and scale with the cast's length (S = cast time / 3; the user,
-- 11:44: "the speed of the cloud appearing on a slower cast should match the
-- speed of the cast bar"); the churning inside the cloud keeps its own pace.
local SM = {
    W = 124.9, H = 60.5,                             -- the cloud at full size (units; the Glow cloud, Dec 17 13:32)
    glowN = 0.24, glowA = 0.55,                      -- its smoke (normal) and its light (added): aethereal, never blown out
    burst = 0.3, flash = 0.2, pull = 0.25, thin = 0.45,
    lead = 6, behind = -10, settle = 0.6,            -- the cloud's center from the head: a little ahead at first, then behind
    churn = 1.1,                                     -- seconds for one loop of its churning
    out = 0.8,                                       -- a finished cast's cloud opens up and fades (seconds, not scaled)
    tile = { wisps = 160, few = 160, streak = 150, strand = 52.4 },   -- units one tile of each strand art covers
    -- a cast opens with strands zipping in from the far end; the puff is born
    -- as they arrive (user Dec 17 14:30). Seconds, barely scaled: as quick on
    -- a 17 s cast as on a 1.5 s one
    zip = { per = 0.3, min = 0.16, max = 0.26, lag = 0.065, span = 36 },
    -- the dark mist behind it all (M1, user 14:41): still, billowing out from
    -- the middle on its own clock, never restarted by a cast
    mist = { a = 0.75, v = 7, ink = { 0.035, 0.03, 0.045 }, rise = 0.3, tileU = 256, tileV = 64, half = 18, over = 4 },
    -- a channel's opening sweep is quick whatever its length (user Dec 17
    -- 16:40: "the fly-in is supposed to be quick, the rest slow")
    chanSweep = 0.35,
}
-- bits of smoke flung out by the burst: angle from "along the strip", speed
local DEBRIS = { { -62, 1.0 }, { -35, 0.8 }, { -12, 1.1 }, { 8, 0.9 }, { 30, 1.0 }, { 55, 0.8 }, { 75, 0.7 } }
-- frame n (from 0) of a 4 x 4 flipbook sheet
local function SheetFrame(tex, n, mirror)
    local cx, cy = n % 4, math.floor(n / 4)
    local u0, u1, v0, v1 = cx / 4, (cx + 1) / 4, cy / 4, (cy + 1) / 4
    if mirror then tex:SetTexCoord(u1, u0, v0, v1) else tex:SetTexCoord(u0, u1, v0, v1) end
end
-- A finished cast: billows roll up and down off the cloud as it fades
-- (user Dec 17 11:58, "I like the way frostbolt ends ... a bit more billowy").
-- On a frame of their own, so a cast starting at once (Create All) doesn't
-- cut them off.
local function CastRollOff(s)
    s.rollT = 0
    s.rollBack = s.channel and true or false          -- a channel's cloud ends by the crest, moving back
    local c = s.color or { 1, 0.69, 0 }
    for _, p in ipairs(s.rollP) do
        p.n:SetVertexColor(c[1] * 0.75, c[2] * 0.75, c[3] * 0.75, 1); p.a:SetVertexColor(Lighter(c, 0.4))
        p.n:SetAlpha(0); p.a:SetAlpha(0)
    end
    s.roll:Show()
end
local function CastRollTick(s, dt)
    local k = (s.rollT or 0) + dt
    s.rollT = k
    if k >= SM.out then s.roll:Hide(); s.rollT = nil; return end
    local e = k / SM.out
    local dir = s.f.mirror and -1 or 1
    local farX = s.f.mirror and 0 or s.w                  -- the cloud finished at the far end
    if s.rollBack then farX, dir = s.w - farX, -dir end   -- (a channel's, at the crest end)
    local w = SM.W * (1 + 0.5 * e)
    local cx = SM.behind + 6 * k
    local a = 0.75 * (1 - e) ^ 1.2 * math.min(1, k / 0.15)
    for j, p in ipairs(s.rollP) do
        local d = (j % 2 == 1) and 1 or -1                -- up, down, up ...
        local x = cx - w * 0.1 - (j - 1) * w * 0.2 + 4 * e
        local y = d * (3 + 12 * e) + 3 * e
        local sz = 16 + 20 * e
        for _, tex in ipairs({ p.n, p.a }) do
            tex:ClearAllPoints(); tex:SetPoint("CENTER", s.roll, "LEFT", farX + dir * x, y); tex:SetSize(sz, sz)
        end
        p.n:SetAlpha(a); p.a:SetAlpha(0.3 * a / 0.75)
    end
end
local CR = { spread = 0.3, gloom = 0.9, red = CAST_RED, ember = { 0.25, 0.03, 0.02 }, hot = { 1, 0.55, 0.15 },
    size = 30, drift = 11 }
CastRedShow = function(s, on)
    s.redT = on and 0 or nil
    if s.halfL then s.halfL:SetValue(0); s.halfR:SetValue(0) end
    for _, t in ipairs(s.red) do t:SetShown(on) end
    if not on then for _, t in ipairs(s.old) do t:SetAlpha(1) end end
    s.oldA = 1
end

local function CastStop(s)
    s.active, s.ending, s.mode, s.dur, s.mistA = nil, nil, nil, nil, 0
    s.frame:Hide()
end

local function CastClearTimer(s)
    if s.bar.ClearTimerDuration then pcall(s.bar.ClearTimerDuration, s.bar) end
end

-- A cast (or channel) has started or changed: show it.
local function CastBegin(s, channel)
    local unit = s.f.unit
    local get = channel and UnitChannelInfo or UnitCastingInfo
    if not get then return false end
    local ok, name, _, _, startMS, endMS = pcall(get, unit)
    if not ok or (not IsSecret(name) and name == nil) then return false end
    local fresh = not s.active or s.ending                -- (a pushback or channel update keeps the cloud going)
    s.active, s.channel, s.ending, s.dur = true, channel, nil, nil
    if fresh then s.k = 0 end
    pcall(s.nameFS.SetText, s.nameFS, name)
    s.nameFS:SetTextColor(CAST_TEXT[1], CAST_TEXT[2], CAST_TEXT[3])
    s.timeFS:SetTextColor(CAST_TEXT[1], CAST_TEXT[2], CAST_TEXT[3])
    s.timeFS:SetText("")
    CastTint(s, CastColor(name))
    s.frame:SetAlpha(1)
    CastRedShow(s, false)
    local bar = s.bar
    CastClearTimer(s)
    if Readable(startMS) and Readable(endMS) and endMS > startMS then
        s.mode, s.startMS, s.endMS = "times", startMS, endMS
        bar:SetMinMaxValues(startMS, endMS)
        local now = GetTime() * 1000
        bar:SetValue(channel and (startMS + endMS - now) or now)
    else
        local getter = channel and UnitChannelDuration or UnitCastingDuration
        local timed = getter and bar.SetTimerDuration and pcall(function()
            local d = getter(unit)
            if not d then error("no timer") end
            bar:SetTimerDuration(d, CAST_TIMER_SMOOTH, channel and CAST_TIMER_REMAINING or CAST_TIMER_ELAPSED)
            s.dur = d
        end)
        if timed then s.mode = "timer"
        else
            s.mode = "none"                    -- nothing to time it by: a full strip until it ends
            bar:SetMinMaxValues(0, 1); bar:SetValue(1)
        end
    end
    -- the cloud keeps pace with the bar: its timings scale with the cast's
    -- length, when the game lets us read it (else as for a 3 s cast)
    local S = 1
    if s.mode == "times" then S = (endMS - startMS) / 3000
    elseif s.mode == "timer" and s.dur then
        local okT, tot = pcall(s.dur.GetTotalDuration, s.dur)
        if okT and Readable(tot) and type(tot) == "number" and tot > 0 then S = tot / 3 end
    end
    s.S = math.max(0.2, math.min(S, 10))
    s.frame:Show()
    return true
end

-- The cast ended: "done" flares and fades; "interrupted" and "failed" turn red and fade.
local function CastFinish(s, kind)
    if not s.active or s.ending then return end
    s.ending, s.endT = kind, 0
    if kind == "done" then
        if s.mode == "times" then s.bar:SetValue(s.channel and s.startMS or s.endMS) end
        s.timeFS:SetText("")
        CastRollOff(s)
    else
        if s.mode ~= "times" and s.mode ~= "none" then CastClearTimer(s) end
        CastRedShow(s, true)
        s.nameFS:SetText(kind == "failed" and "Failed" or "Interrupted")
        s.nameFS:SetTextColor(1, 0.35, 0.3)
        s.timeFS:SetText("")
    end
end

-- Seconds left, when the game lets us read it (nil when hidden).
local function CastLeft(s)
    if s.mode == "times" then return (s.endMS - GetTime() * 1000) / 1000 end
    if s.mode == "timer" and s.dur then
        local ok, left = pcall(s.dur.GetRemainingDuration, s.dur)
        if ok and Readable(left) then return left end
    end
end

-- The cast or channel stopped. The game reports a broken channel (a tame
-- broken by damage, user Dec 15 16:42 video) as an ordinary stop, so a stop
-- with time still left counts as interrupted; at the end it's done.
local EARLY = 0.4
local function CastStopped(s)
    local left = CastLeft(s)
    CastFinish(s, (left and left > EARLY) and "interrupted" or "done")
end

-- The smoke, each frame (while casting, and as a finished cast fades).
local function Smoke(s)
    local S, k0, t = s.S or 1, s.k or 0, s.t or 0
    local mirror, chan = s.f.mirror, s.channel
    -- a cast's strands zip in first; the puff's own clock starts as they arrive
    local ZIP = math.max(SM.zip.min, math.min(SM.zip.max, SM.zip.per * S))
    local k = chan and k0 or (k0 - ZIP)
    local dir = mirror and -1 or 1
    local fill, head, near = s.fill, s.head, s.near
    local out = (s.ending == "done") and (s.endT or 0) or 0
    local e = math.min(1, out / SM.out)
    local fade = 1 - e
    local BURST = chan and math.min(SM.chanSweep, SM.burst * S) or SM.burst * S
    local GN, GA = SM.glowN, SM.glowA                    -- the Glow cloud's smoke and light (user 13:32)
    local function Ease(x) x = math.max(0, math.min(1, x)); return x * x * (3 - 2 * x) end
    local born = (k >= 0) and 1 or 0                         -- nothing of the cloud before the puff
    local tr = chan and 1 or Ease(k / 0.15)                  -- the trail comes with the puff
    -- a cast's cloud: a little ahead of the head as it bursts out, then just
    -- behind it (the wind has it); a finished one drifts on a little
    local off = SM.lead + (SM.behind - SM.lead) * Ease(k / (SM.settle * S)) + 6 * out   -- eased: no kink when it settles
    local function At(tex, x, y, w, h)
        tex:ClearAllPoints(); tex:SetPoint("CENTER", fill, head, dir * x, y); tex:SetSize(w, h)
    end
    local function Pair(p, an, aa) p.n:SetAlpha(an); p.a:SetAlpha(aa) end
    -- Two flipbook frames cross-fading: the added light just splits (a(1-f) +
    -- a f = a), but stacked smoke covers 1 - (1-a1)(1-a2), which dips halfway
    -- through each fade (a shimmer, ~15 times a second in the user's Dec 17
    -- 12:45 clip). So the frame underneath is made up to keep the total at a.
    local function XFade(ps, a, f, la)
        local a2 = a * f
        local a1 = a2 < 1 and (a - a2) / (1 - a2) or 0
        ps[1].n:SetAlpha(a1); ps[2].n:SetAlpha(a2)
        ps[1].a:SetAlpha(la * (1 - f)); ps[2].a:SetAlpha(la * f)
    end
    local function Scroll(tex, u0, tileU, wd)
        u0 = u0 % 1                         -- tiled: kept in SetTexCoord's range (Dec 21)
        local span = (wd or s.w) / tileU
        if mirror then tex:SetTexCoord(u0 + span, u0, 0, 1) else tex:SetTexCoord(u0, u0 + span, 0, 1) end
    end
    local q = math.max(0, math.min(1, k / BURST))
    -- a channel (option B, user 12:55-13:32): the bar fills with smoke in a
    -- quick sweep, then a glowing edge eats it back toward the crest, and its
    -- strands blow that way too; a cast's smoke blows outward
    local ws = chan and -1 or 1
    local sweep = chan and Ease(q) or 1
    -- its front, and the bar's far end once full, fade over the last 15%
    s.sweepM:SetWidth(math.max(0.01, chan and s.w * sweep or s.w + 80))
    s.wispsM:SetWidth(chan and 160 or 80)
    -- the trail: many wisps just behind the cloud, three strands the rest of
    -- the way, one strand at the crest end
    for j, p in ipairs(s.wisps) do
        local sp, bob = 0.1 + 0.05 * (j - 1), 1.2 * math.sin(t * (1.6 + 0.4 * (j - 1)) + (j - 1))
        for _, tex in ipairs({ p.n, p.a }) do
            Scroll(tex, -ws * t * sp + (j - 1) * 0.5, SM.tile.wisps)
            tex:ClearAllPoints(); tex:SetPoint("LEFT", s.frame, "LEFT", 0, bob); tex:SetPoint("RIGHT", s.frame, "RIGHT", 0, bob)
            tex:SetHeight(p.h)
        end
        Pair(p, 0.5 * fade * tr, 0.5 * fade * tr)
    end
    local fb = 1.0 * math.sin(t * 1.3)
    for _, tex in ipairs({ s.few.n, s.few.a }) do
        Scroll(tex, -ws * t * 0.12, SM.tile.few)
        tex:ClearAllPoints(); tex:SetPoint("LEFT", s.frame, "LEFT", 0, fb); tex:SetPoint("RIGHT", s.frame, "RIGHT", 0, fb)
    end
    Pair(s.few, 0.5 * fade * tr, 0.55 * fade * tr)
    Scroll(s.strandT, -ws * t * 0.398, SM.tile.strand)
    s.strandT:SetAlpha(0.45 * fade * tr)
    -- a cast's opening (user Dec 17 14:30: "strands zip in from the right
    -- resulting in the puff"): a fan of strands, fixed in place and meeting at
    -- the puff's spot; a mask shows the stretch from their tip, speeding in,
    -- to their tail a little behind. Gone as the tail arrives
    local Z = SM.zip
    local Xp, X1 = 8, s.w + 6
    local function ZE(x) x = math.max(0, math.min(1, x)); return x ^ 1.6 end
    local tip = X1 - (X1 - Xp) * ZE(k0 / ZIP)
    local tail = X1 + 30 - (X1 + 30 - Xp) * ZE((k0 - Z.lag) / ZIP)
    if not chan and tail - tip > 0.5 then
        s.zipM:ClearAllPoints()
        s.zipM:SetPoint("TOP" .. near, s.frame, "TOP" .. near, dir * tip, 24)
        s.zipM:SetPoint("BOTTOM" .. near, s.frame, "BOTTOM" .. near, dir * tip, -24)
        s.zipM:SetWidth(tail - tip)
        Pair(s.zip, 0.5, 0.9)
    else
        Pair(s.zip, 0, 0)
    end
    -- the burst, then the cloud: one smoke throughout. The puff cross-fades
    -- into the cloud over the burst's last third, at the same spot and size,
    -- and the cloud's second lump fades in after (user Dec 17 12:36)
    local pull = math.max(0, math.min(1, (k - 0.5 * BURST) / (SM.pull * S)))
    local dd = Ease((k - BURST) / (SM.thin * S))
    local X = 0.35 * BURST
    local cw, sc, sh, cx
    if chan then
        cw = (k > BURST) and Ease((k - BURST) / (0.3 * S) + 0.3) or 0   -- appears at the edge once the bar has filled
        sc, sh, dd, cx = 1, 0, 0.45, 2 + 6 * out
    else
        cw = Ease((k - (BURST - X)) / X)                     -- the cloud's share (0 in the burst, 1 after)
        sc = (0.35 + 0.95 * (1 - math.exp(-q * 6)) / (1 - math.exp(-6))) / 1.3   -- grows to full size, never shrinks back
        sh = 1.6 * (1 - q) * math.sin(k * 140)               -- a shake, dying away
        cx = off + sh
    end
    local grow = 1 + 0.5 * e
    local w, h = SM.W * sc * grow, SM.H * sc * grow
    local y0 = sh * 0.6 + 1.2 * math.sin(t * 3) * cw
    -- the opening puff (casts)
    if not chan and cw < 1 and born > 0 then
        local ph = q ^ 0.6 * 11
        local n = math.min(10, math.floor(ph))
        local nf = math.min(1, ph - n)
        SheetFrame(s.burstP[1].n, n, mirror); SheetFrame(s.burstP[1].a, n, mirror)
        SheetFrame(s.burstP[2].n, n + 1, mirror); SheetFrame(s.burstP[2].a, n + 1, mirror)
        for _, p in ipairs(s.burstP) do At(p.n, cx, y0, w, h); At(p.a, cx, y0, w, h) end
        XFade(s.burstP, GN * (1 - cw), nf, GA * (1 - cw))
    else
        for _, p in ipairs(s.burstP) do Pair(p, 0, 0) end
    end
    -- bits of smoke flung out: from the crest end for a cast; for a channel
    -- from its sweep's front, flung back toward the crest
    for i, tex in ipairs(s.debris) do
        if q < 1 and born > 0 then
            local deg, v = DEBRIS[i][1], DEBRIS[i][2]
            local r = 150 * v * (1 - math.exp(-k / S * 9)) / 9
            local ss = 7 + 9 * q
            local x = chan and (s.w * sweep - (8 + r * math.cos(math.rad(deg)))) or (8 + r * math.cos(math.rad(deg)))
            tex:ClearAllPoints()
            tex:SetPoint("CENTER", s.frame, near, dir * x, r * math.sin(math.rad(deg)) * 0.55)
            tex:SetSize(ss, ss); tex:SetAlpha(0.9 * (1 - q) ^ 0.7)
        else
            tex:SetAlpha(0)
        end
    end
    -- the cloud: its churning is a 16-frame loop, each frame cross-faded into the next
    local ph = (t / SM.churn) * 16
    local n = math.floor(ph) % 16
    local nf = ph - math.floor(ph)
    local ca = cw * fade
    for i, p in ipairs(s.cloudP) do
        local fr = (i == 1) and n or (n + 1) % 16
        SheetFrame(p.n, fr, mirror); SheetFrame(p.a, fr, mirror)
        At(p.n, cx, y0, w, h); At(p.a, cx, y0, w, h)
    end
    XFade(s.cloudP, GN * ca, nf, GA * ca)
    -- a second lump just behind it
    local c2 = chan and ca or Ease((k - (BURST - X)) / (X + 0.3 * S)) * fade
    local y2 = -1.5 * math.sin(t * 2.3 + 1)
    for i, p in ipairs(s.cloud2P) do
        local fr = (i == 1) and (n + 8) % 16 or (n + 9) % 16
        SheetFrame(p.n, fr, mirror); SheetFrame(p.a, fr, mirror)
        At(p.n, cx - 0.235 * w, y2, 0.85 * w, 0.9 * h); At(p.a, cx - 0.235 * w, y2, 0.85 * w, 0.9 * h)
    end
    XFade(s.cloud2P, 0.7 * GN * c2, nf, 0.7 * GA * c2)
    -- its top and bottom drift apart and fade; its middle carries on (user
    -- 11:42), and a finished one opens up again as it fades (11:58). The
    -- drifting parts are the rest of the same cloud, so before they move the
    -- band and they add up to the whole cloud: nothing dims when it starts
    local hh = h * 0.5 * (1 - 0.62 * dd) * (1 + 1.3 * e)
    local mh = hh * 50 / 15                              -- the band art: half 15 of 50 units
    s.bandM:ClearAllPoints(); s.bandM:SetPoint("CENTER", fill, head, dir * cx, y0); s.bandM:SetSize(w * 1.25, mh)
    local da = (1 - dd) ^ 1.4 * ca
    for i, p in ipairs(s.driftP) do
        local yd = y0 + ((i == 1) and 8 or -8) * dd
        SheetFrame(p.n, n, mirror); SheetFrame(p.a, n, mirror)
        At(p.n, cx, yd, w, h); At(p.a, cx, yd, w, h)
        Pair(p, 0.85 * GN * da, 0.6 * GA * da)
        local m = (i == 1) and s.outerT or s.outerB
        m:ClearAllPoints(); m:SetPoint("CENTER", p.n, "CENTER", 0, (i == 1) and -8 * dd or 8 * dd); m:SetSize(w * 1.25, mh)
    end
    -- the stretched smoke: a cast's cloud pulled out behind it into streaks,
    -- as tall as its middle where it leaves it (user 11:38, 12:04); a
    -- channel's whole remaining bar, a band of smoke up to its burning edge
    if s.tearChan ~= chan then
        s.tearChan = chan
        s.tearM:SetTexture(ART .. (chan and (mirror and "cast_mask_uptom" or "cast_mask_upto") or (mirror and "cast_mask_tearm" or "cast_mask_tear")),
            "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
    end
    for _, tex in ipairs({ s.tear.n, s.tear.a }) do
        Scroll(tex, -ws * t * 0.3, SM.tile.streak)
        tex:SetHeight(chan and 32 or math.max(8, 2.1 * hh))
    end
    s.tearM:ClearAllPoints()
    if chan then
        s.tearM:SetPoint("TOP" .. near, s.frame, "TOP" .. near, 0, 24)
        s.tearM:SetPoint("BOTTOM" .. near, s.frame, "BOTTOM" .. near, 0, -24)
        s.tearM:SetPoint("TOP" .. head, fill, "TOP" .. head, dir * 6, 24)    -- fading out just past the edge
        s.tearM:SetPoint("BOTTOM" .. head, fill, "BOTTOM" .. head, dir * 6, -24)
        Pair(s.tear, 0.6 * fade, 0.45 * fade)
    else
        local tw = 209 * (28 + 18 * dd) / 37
        s.tearM:SetPoint("TOP" .. head, fill, "TOP" .. head, dir * (cx + 0.1 * w), 24)
        s.tearM:SetPoint("BOTTOM" .. head, fill, "BOTTOM" .. head, dir * (cx + 0.1 * w), -24)
        s.tearM:SetWidth(tw)
        local ta = (0.4 + 0.6 * pull) * fade * tr       -- as bright as the cloud where they meet
        Pair(s.tear, GN * ta, GA * ta)
    end
    -- a channel's leavings: thinning wisps rising off where it has burned away
    local lv = chan and (k > BURST) and fade or 0
    for j, p in ipairs(s.leave) do
        local u = t * (0.2 + 0.1 * (j - 1))
        for _, tex in ipairs({ p.n, p.a }) do
            Scroll(tex, u, SM.tile.wisps)
            tex:ClearAllPoints()
            local yy = -1 + 6 * (j - 1) + 2 * math.sin(t + j - 1)
            -- within the bar; the sweep's soft far end fades them there (1.23.1
            -- ran them 60 past it: a speckled block beyond the bar, Dec 17 16:48)
            tex:SetPoint("LEFT", s.frame, "LEFT", 0, yy); tex:SetPoint("RIGHT", s.frame, "RIGHT", 0, yy)
        end
        Pair(p, 0.75 * (0.85 - 0.25 * (j - 1)) * lv, 0.3 * (0.85 - 0.25 * (j - 1)) * lv)
    end
    -- the glowing edge where a channel burns
    s.edgeT:SetAlpha(chan and 0.22 * fade * Ease((k - BURST) / (0.3 * S)) or 0)
    -- the soft flash as a cast bursts
    s.flashT:ClearAllPoints(); s.flashT:SetPoint("CENTER", s.frame, near, dir * 8, 0)
    local fk = k / (SM.flash * S)
    s.flashT:SetAlpha((not chan and fk < 1 and born > 0) and 0.5 * (1 - fk) ^ 1.5 or 0)
    -- the dark mist: still, the whole strip, its billows rolling out from the
    -- middle on the game's clock (the same pace under every cast); only its
    -- strength follows the cast (s.mistA, eased in CastTick)
    local M = SM.mist
    local T = GetTime()
    local span = (s.w + 12) / M.tileU
    local hv, ov = M.half / M.tileV, M.over / M.tileV
    for i, tex in ipairs(s.mist) do
        local up = (i % 2 == 1)
        local v = (i <= 2) and M.v or M.v * 1.35
        local du = (i <= 2) and -0.6 * T or (0.4 * T + 40)
        local u0 = ((du + (up and 0 or 97)) / M.tileU) % 1         -- kept small: big texture coordinates lose precision
        local c0 = (-v * T / M.tileV + ((i <= 2) and 0 or 20 / M.tileV)) % 1
        -- each half reaches 4 units over the middle line, where the two cross-fade
        if up then tex:SetTexCoord(u0, u0 + span, c0 + hv, c0 - ov)
        else tex:SetTexCoord(u0, u0 + span, c0 - ov, c0 + hv) end
    end
    local ma = s.mistA or 0
    for _, tex in ipairs(s.mist) do tex:SetAlpha(ma) end
end

local function CastTick(s, dt)
    s.t = (s.t or 0) + dt
    s.k = (s.k or 0) + dt
    -- the mist comes up over 0.3 s and goes as the cast's smoke fades
    local mt = (s.active and not s.ending) and 1 or 0
    local ma = s.mistA or 0
    s.mistA = (mt > ma) and math.min(mt, ma + dt / SM.mist.rise) or math.max(mt, ma - dt / SM.out)
    local t = s.t
    local function Scroll(tex, u0)
        u0 = u0 % 1                         -- tiled: kept in SetTexCoord's range (Dec 21)
        local span = s.w / CAST_TILE
        if s.f.mirror then tex:SetTexCoord(u0 + span, u0, 0, 1) else tex:SetTexCoord(u0, u0 + span, 0, 1) end
    end
    if s.ending and s.redT then
        s.endT = s.endT + dt
        local k = s.endT
        if k >= CR.spread + CR.gloom then CastStop(s); return end
        -- the casting flame and smoke fade out fast under the red
        s.oldA = math.max(0, 1 - k / 0.25)
        for _, tex in ipairs(s.old) do tex:SetAlpha(s.oldA) end
        -- the two fronts run out from the middle
        local frac = math.min(1, (k / CR.spread) ^ 0.7)
        s.halfL:SetValue(frac); s.halfR:SetValue(frac)
        -- then it dims toward a dark ember and fades into smoke
        local g = math.max(0, (k - CR.spread) / CR.gloom)
        local a = 1 - g ^ 1.4
        local r1, r2 = CR.red, CR.ember
        local cr, cg, cb = r1[1] * (1 - 0.65 * g) + r2[1] * 0.65 * g, r1[2] * (1 - 0.65 * g) + r2[2] * 0.65 * g,
            r1[3] * (1 - 0.65 * g) + r2[3] * 0.65 * g
        local hk = (1 - g) * 0.7
        local hr, hg, hb = cr + (CR.hot[1] - cr) * hk, cg + (CR.hot[2] - cg) * hk, cb + (CR.hot[3] - cb) * hk
        s.rGlow:SetVertexColor(cr, cg, cb, 0.45 * a)
        -- each puff catches as the front reaches it, swells and rolls out past
        -- the strip, turning; behind it dark smoke drifts off
        for i, pf in ipairs(s.puffs) do
            local age = k - pf.ti
            if age < 0 then
                pf.red:SetVertexColor(1, 1, 1, 0); pf.core:SetVertexColor(1, 1, 1, 0); pf.smoke:SetVertexColor(1, 1, 1, 0)
            else
                local sz = CR.size * pf.sc * (0.45 + 0.55 * math.min(1, age / 0.15)) * (1 + 0.6 * math.min(1, age))
                local y = pf.d * CR.drift * (1 - math.exp(-age * 2.5)) + 1.5 * math.sin(t * 5 + i)
                local rot = math.rad(i * 47 + age * 70 * pf.spin)
                pf.red:ClearAllPoints(); pf.red:SetPoint("CENTER", pf.at, "CENTER", 0, y)
                pf.red:SetSize(sz, sz); pf.red:SetRotation(rot)
                pf.red:SetVertexColor(cr, cg, cb, 0.85 * a)
                pf.core:ClearAllPoints(); pf.core:SetPoint("CENTER", pf.at, "CENTER", 0.1 * sz, y + 0.05 * sz)
                pf.core:SetSize(sz * 0.6, sz * 0.6); pf.core:SetRotation(-rot)
                pf.core:SetVertexColor(hr, hg, hb, 0.8 * a)
                if age > 0.25 then
                    local sa = math.min(1, (age - 0.25) / 0.3) * (1 - g * g)
                    pf.smoke:ClearAllPoints()
                    pf.smoke:SetPoint("CENTER", pf.at, "CENTER", 0, y + pf.d * 6 * math.min(1, age - 0.25) + 4 * (age - 0.25))
                    pf.smoke:SetSize(sz * 1.3, sz * 1.3); pf.smoke:SetRotation(rot + 0.5)
                    pf.smoke:SetVertexColor(0.03, 0.02, 0.02, 0.8 * sa)
                else
                    pf.smoke:SetVertexColor(0.03, 0.02, 0.02, 0)
                end
            end
        end
        local lk = 0.3 * (1 - g)
        s.rBody:SetVertexColor(cr + (1 - cr) * lk, cg + (1 - cg) * lk, cb + (1 - cb) * lk, a)
        local tip = math.max(0, 1 - math.max(0, k - CR.spread) / 0.1)
        s.rTipL:SetAlpha(1.1 * tip > 1 and 1 or 1.1 * tip); s.rTipR:SetAlpha(1.1 * tip > 1 and 1 or 1.1 * tip)
        s.nameFS:SetAlpha(math.max(0, 1 - g ^ 2))
        -- the billows roll and swell
        Scroll(s.rBody, t * 0.55); Scroll(s.rGlow, 0)
        return
    elseif s.ending then
        s.endT = s.endT + dt
        if s.endT >= SM.out then CastStop(s); return end
        s.nameFS:SetAlpha(math.max(0, 1 - s.endT / 0.4))
    elseif s.mode == "times" then
        local now = GetTime() * 1000
        s.bar:SetValue(s.channel and (s.startMS + s.endMS - now) or now)
        local left = (s.endMS - now) / 1000
        if left <= 0 then CastFinish(s, "done") else s.timeFS:SetFormattedText("%.1f", left) end
    elseif s.mode == "timer" and s.dur then
        -- the time left may be hidden; a hidden number can still be shown
        if not pcall(function() s.timeFS:SetFormattedText("%.1f", s.dur:GetRemainingDuration()) end) then s.timeFS:SetText("") end
    end
    if not s.ending then s.nameFS:SetAlpha(1) end
    Smoke(s)
end

local function MakeCastStrip(f)
    local spec = f.spec
    local x0, w = f.cx + CAST_X0, spec.capW - CAST_PAD - CAST_X0
    local c = CreateFrame("Frame", nil, f)
    c:SetFrameLevel(f:GetFrameLevel() + 6)
    if c.EnableMouse then c:EnableMouse(false) end
    Place(f, c, x0, f.capTop - 3 - CAST_H, w, CAST_H)
    local bar = CreateFrame("StatusBar", nil, c)
    bar:SetAllPoints(c)
    bar:SetStatusBarTexture(ART .. "cast_mask_solid")
    bar:SetMinMaxValues(0, 1); bar:SetValue(0)
    if f.mirror and bar.SetReverseFill then bar:SetReverseFill(true) end
    if bar.EnableMouse then bar:EnableMouse(false) end
    local fill = bar:GetStatusBarTexture()
    fill:SetAlpha(0)                                     -- only its edge matters: the head
    local head = f.mirror and "LEFT" or "RIGHT"          -- the fill's moving edge
    local far, near = head, f.mirror and "RIGHT" or "LEFT"

    local function Mask(file)
        local m = c:CreateMaskTexture()
        m:SetTexture(ART .. file, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
        return m
    end
    -- everything up to the head, fading out just past it (a hard cut there
    -- showed as a vertical line on a channel, user Dec 17 16:41)
    local upTo = Mask(f.mirror and "cast_mask_uptom" or "cast_mask_upto")
    upTo:SetPoint("TOPLEFT", fill, "TOPLEFT", f.mirror and -6 or 0, 24)
    upTo:SetPoint("BOTTOMRIGHT", fill, "BOTTOMRIGHT", f.mirror and 0 or 6, -24)
    -- the crest end fades in and narrows to a point (the interrupt's red flame)
    local tail = Mask(f.mirror and "cast_mask_startm" or "cast_mask_start")
    tail:SetPoint("TOPLEFT", c, "TOPLEFT", 0, 24)
    tail:SetPoint("BOTTOMRIGHT", c, "BOTTOMRIGHT", 0, -24)
    -- the smoke's trail narrows toward the crest end to a single strand, its
    -- top and bottom edges ragged so no straight edge shows (user Dec 17 11:34,
    -- 11:58: "I can clearly see the cast bar rectangle")
    local funnel = Mask(f.mirror and "cast_mask_funnelm" or "cast_mask_funnel")
    funnel:SetPoint("TOPLEFT", c, "TOPLEFT", 0, 24)
    funnel:SetPoint("BOTTOMRIGHT", c, "BOTTOMRIGHT", 0, -24)
    -- the stretched cloud's own funnel: wider, so it leaves the cloud at the
    -- cloud's height (user Dec 17 12:36, "seamless")
    local funnelT = Mask(f.mirror and "cast_mask_funneltm" or "cast_mask_funnelt")
    funnelT:SetPoint("TOPLEFT", c, "TOPLEFT", 0, 24)
    funnelT:SetPoint("BOTTOMRIGHT", c, "BOTTOMRIGHT", 0, -24)
    -- the many wisps: the 80 units just behind the head
    local wispsM = Mask(f.mirror and "cast_mask_wispsm" or "cast_mask_wisps")
    wispsM:SetPoint("TOP" .. head, fill, "TOP" .. head, 0, 24)
    wispsM:SetPoint("BOTTOM" .. head, fill, "BOTTOM" .. head, 0, -24)
    wispsM:SetWidth(80)
    -- the single strand: the crest end's first 60 units
    local strandM = Mask(f.mirror and "cast_mask_strandm" or "cast_mask_strand")
    strandM:SetPoint("TOP" .. near, c, "TOP" .. near, 0, 24)
    strandM:SetPoint("BOTTOM" .. near, c, "BOTTOM" .. near, 0, -24)
    strandM:SetWidth(60)
    -- the stretched cloud behind the head (moved and widened in CastTick)
    local tearM = Mask(f.mirror and "cast_mask_tearm" or "cast_mask_tear")
    -- a channel fills the bar in a quick sweep from the crest (width set in CastTick)
    local sweepM = Mask(f.mirror and "cast_mask_sweepm" or "cast_mask_sweep")
    sweepM:SetPoint("TOP" .. near, c, "TOP" .. near, 0, 24)
    sweepM:SetPoint("BOTTOM" .. near, c, "BOTTOM" .. near, 0, -24)
    sweepM:SetWidth(w + 40)
    -- a cast's zipping strands: the stretch from their tip to their tail (moved each frame)
    local zipM = Mask(f.mirror and "cast_mask_zipm" or "cast_mask_zip")
    zipM:SetPoint("TOP" .. near, c, "TOP" .. near, 0, 24); zipM:SetPoint("BOTTOM" .. near, c, "BOTTOM" .. near, 0, -24)
    zipM:SetWidth(1)
    -- where the dark mist lies: the strip and 6 units past each end, soft ends,
    -- ragged edges; one for the billows above the middle, one for below
    local mistMT, mistMB = Mask("cast_mask_mistt"), Mask("cast_mask_mistb")
    for _, m in ipairs({ mistMT, mistMB }) do
        m:SetPoint("TOPLEFT", c, "LEFT", -6, 18); m:SetPoint("BOTTOMRIGHT", c, "RIGHT", 6, -18)
    end
    -- a channel's leavings: the 60 units past its burning edge (the far side of the head)
    local leaveM = Mask(f.mirror and "cast_mask_leavem" or "cast_mask_leave")
    leaveM:SetPoint("TOP" .. near, fill, "TOP" .. head, 0, 24)
    leaveM:SetPoint("BOTTOM" .. near, fill, "BOTTOM" .. head, 0, -24)
    leaveM:SetWidth(60)
    -- the cloud's middle band, and what's outside it (its drifting top and bottom)
    local bandM = Mask("cast_mask_band")
    local outerT, outerB = Mask("cast_mask_outer"), Mask("cast_mask_outerb")

    local function Tile(file, layer, sub, h, blend, masks)
        local t = c:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(ART .. file, "REPEAT", "CLAMP")    -- wraps left-right, scrolled in CastTick
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        t:SetPoint("LEFT", c, "LEFT", 0, 0); t:SetPoint("RIGHT", c, "RIGHT", 0, 0); t:SetHeight(h)
        if blend then t:SetBlendMode(blend) end
        for _, m in ipairs(masks) do t:AddMaskTexture(m) end
        return t
    end
    local function Spot(file, layer, sub, w2, h2, blend, masks)
        local t = c:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(ART .. file)
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        t:SetSize(w2, h2)
        if blend then t:SetBlendMode(blend) end
        for _, m in ipairs(masks or {}) do t:AddMaskTexture(m) end
        if f.mirror then t:SetTexCoord(1, 0, 0, 1) end
        return t
    end
    local s = { f = f, frame = c, bar = bar, fill = fill, w = w, head = head, near = near }
    s.N, s.A = { trail = {}, cloud = {}, rush = {}, leave = {} }, { trail = {}, cloud = {}, rush = {}, leave = {} }
    -- the dark mist (BACKGROUND, under everything): billows above and below
    -- the middle line, scrolled outward, cross-fading where they meet
    s.mist = {}
    for i = 1, 4 do
        local t = c:CreateTexture(nil, "BACKGROUND", nil, -8 + i)
        t:SetTexture(ART .. ((i <= 2) and "cast_mist1" or "cast_mist2"), "REPEAT", "REPEAT")
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        local up = (i % 2 == 1)
        local o = up and -SM.mist.over or SM.mist.over
        t:SetPoint(up and "BOTTOMLEFT" or "TOPLEFT", c, "LEFT", -6, o)
        t:SetPoint(up and "BOTTOMRIGHT" or "TOPRIGHT", c, "RIGHT", 6, o)
        t:SetHeight(SM.mist.half + SM.mist.over)
        t:SetVertexColor(SM.mist.ink[1], SM.mist.ink[2], SM.mist.ink[3], SM.mist.a)
        t:AddMaskTexture(up and mistMT or mistMB); t:SetAlpha(0)
        s.mist[i] = t
    end

    s.smokeN, s.smokeA = {}, {}
    -- a smoke shape drawn twice: the smoke (normal) and its soft light (added)
    local function Two(make, kind)
        kind = kind or "cloud"
        local p = { n = make(nil), a = make("ADD") }
        s.smokeN[#s.smokeN + 1] = p.n; s.smokeA[#s.smokeA + 1] = p.a
        table.insert(s.N[kind], p.n); table.insert(s.A[kind], p.a)
        return p
    end
    -- the trail (BACKGROUND): the stretched cloud, the wisps, three strands, one strand
    s.tear = Two(function(bl) return Tile("cast_streak", "BACKGROUND", bl and 1 or 0, 40, bl, { tearM, funnelT, sweepM }) end)
    s.wisps = {}
    for j, file in ipairs({ "cast_wisps1", "cast_wisps2" }) do
        local p = Two(function(bl) return Tile(file, "BACKGROUND", (bl and 3 or 2) + 2 * (j - 1), 24 + 6 * (j - 1), bl, { wispsM, funnel, sweepM }) end, "trail")
        p.h = 24 + 6 * (j - 1)
        s.wisps[j] = p
    end
    s.few = Two(function(bl) return Tile("cast_few", "BACKGROUND", bl and 7 or 6, 24, bl, { upTo, funnel, sweepM }) end, "trail")
    s.strandT = Tile("cast_strand", "BORDER", -8, 6.5, "ADD", { upTo, strandM, sweepM })
    -- a cast's opening: strands zipping in from the far end, a fan fixed in
    -- place from the puff's spot to past the far end (user Dec 17 14:30)
    s.zip = Two(function(bl)
        local t = c:CreateTexture(nil, "BORDER", nil, bl and -5 or -6)
        t:SetTexture(ART .. (f.mirror and "cast_zipm" or "cast_zip"))
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        local dir = f.mirror and -1 or 1
        t:SetPoint(near, c, near, dir * 8, 0); t:SetPoint(far == "RIGHT" and "RIGHT" or "LEFT", c, far, dir * SM.zip.span, 0)
        t:SetHeight(30)
        if bl then t:SetBlendMode(bl) end
        t:AddMaskTexture(zipM)
        return t
    end, "rush")
    -- a channel's leavings, rising off behind its burning edge
    s.leave = {}
    for j = 1, 3 do
        s.leave[j] = Two(function(bl) return Tile((j % 2 == 1) and "cast_wisps1" or "cast_wisps2", "BORDER", (bl and -1 or -2) + 2 * (j - 1), 30, bl, { leaveM, sweepM }) end, "leave")
    end
    -- the cloud (ARTWORK): its drifting top and bottom, a second lump behind
    -- it, the cloud, and the burst; each flipbook frame cross-faded into the next
    s.driftP, s.drift = {}, {}
    for i, m in ipairs({ outerT, outerB }) do
        local p = Two(function(bl) local t = Spot("cast_cloud", "ARTWORK", bl and -1 or -2, SM.W, SM.H, bl, { m })
            t:SetPoint("CENTER", fill, head, 0, 0); return t end)
        s.driftP[i], s.drift[i] = p, p.n
    end
    local function Flip(file, sub, masks)
        local ps = {}
        for i = 1, 2 do
            ps[i] = Two(function(bl) local t = Spot(file, "ARTWORK", sub + (bl and 1 or 0), SM.W, SM.H, bl, masks)
                t:SetPoint("CENTER", fill, head, 0, 0); return t end)
        end
        return ps
    end
    s.cloud2P = Flip("cast_cloud", 1, { bandM })
    s.cloudP = Flip("cast_cloud", 3, { bandM })
    s.burstP = Flip("cast_puff", 5, {})
    s.debris = {}
    for i = 1, #DEBRIS do
        local t = Spot("cast_cloud", "ARTWORK", 7, 8, 8)
        SheetFrame(t, (i * 5) % 16, f.mirror)
        t:SetPoint("CENTER", c, near, 0, 0); t:SetAlpha(0)
        s.debris[i] = t
    end
    s.flashT = Spot("cast_head", "ARTWORK", 7, 44, 36, "ADD")
    s.flashT:SetPoint("CENTER", c, near, f.mirror and -8 or 8, 0); s.flashT:SetAlpha(0)
    s.bandM, s.outerT, s.outerB, s.tearM = bandM, outerT, outerB, tearM
    s.sweepM, s.zipM, s.wispsM = sweepM, zipM, wispsM
    -- the glowing edge where a channel burns
    s.edgeT = Spot("cast_head", "ARTWORK", 7, 18, 28, "ADD")
    s.edgeT:SetPoint("CENTER", fill, head, 0, 0); s.edgeT:SetAlpha(0)
    s.old = {}
    for _, t in ipairs(s.smokeN) do s.old[#s.old + 1] = t end
    for _, t in ipairs(s.smokeA) do s.old[#s.old + 1] = t end
    for _, t in ipairs(s.debris) do s.old[#s.old + 1] = t end
    s.old[#s.old + 1] = s.strandT; s.old[#s.old + 1] = s.flashT; s.old[#s.old + 1] = s.edgeT
    for _, t in ipairs(s.mist) do s.old[#s.old + 1] = t end
    -- a finished cast's billows (CastRollOff): their own frame, just under the
    -- strip, so a new cast neither hides nor fades them
    local roll = CreateFrame("Frame", nil, f)
    roll:SetAllPoints(c)
    roll:SetFrameLevel(math.max(0, c:GetFrameLevel() - 1))
    roll:Hide()
    s.roll, s.rollP = roll, {}
    for j = 1, 5 do
        local p = {}
        for _, bl in ipairs({ false, true }) do
            local tex = roll:CreateTexture(nil, "ARTWORK", nil, bl and 1 or 0)
            tex:SetTexture(ART .. "cast_cloud")
            if tex.SetSnapToPixelGrid then tex:SetSnapToPixelGrid(false); tex:SetTexelSnappingBias(0) end
            if bl then tex:SetBlendMode("ADD") end
            SheetFrame(tex, (j * 3) % 16, f.mirror)
            tex:SetSize(16, 16); tex:SetPoint("CENTER", roll, "LEFT", 0, 0)
            if bl then p.a = tex else p.n = tex end
        end
        s.rollP[j] = p
    end
    roll:SetScript("OnUpdate", function(_, dt) CastRollTick(s, dt) end)
    -- the interrupt's red flame. Two helper bars grow out from the middle of
    -- the burned part (one each way), so the fronts follow the cast's real
    -- progress without reading it (the time can be hidden in combat); a soft
    -- mask laid between their ends shows the red only inside the spread.
    local function Half(a1, p1, a2, p2, rev)
        local hb = CreateFrame("StatusBar", nil, c)
        hb:SetPoint(a1, fill, p1, 0, 0); hb:SetPoint(a2, fill, p2, 0, 0)
        hb:SetStatusBarTexture(ART .. "cast_mask_solid")
        hb:SetMinMaxValues(0, 1); hb:SetValue(0)
        if rev and hb.SetReverseFill then hb:SetReverseFill(true) end
        if hb.EnableMouse then hb:EnableMouse(false) end
        local ft = hb:GetStatusBarTexture(); ft:SetAlpha(0)
        return hb, ft
    end
    local fL, fR
    s.halfL, fL = Half("TOPLEFT", "TOPLEFT", "BOTTOMRIGHT", "BOTTOM", true)    -- middle -> crest end
    s.halfR, fR = Half("TOPLEFT", "TOP", "BOTTOMRIGHT", "BOTTOMRIGHT")         -- middle -> head
    local spread = Mask("cast_mask_spread")
    spread:SetPoint("TOPLEFT", fL, "TOPLEFT", -8, 24)
    spread:SetPoint("BOTTOMRIGHT", fR, "BOTTOMRIGHT", 8, -24)
    s.rGlow = Tile("cast_glow", "OVERLAY", -8, 26, "ADD", { spread, tail })
    s.rBody = Tile("cast_flame", "OVERLAY", -5, 16, nil, { spread, tail })
    -- 8 points along the burned part, at 1/16, 3/16 .. 15/16, by halving it
    -- three times (anchors only: its length may be hidden in combat)
    local function Halves(r)
        local a = CreateFrame("Frame", nil, c); a:SetPoint("TOPLEFT", r, "TOPLEFT"); a:SetPoint("BOTTOMRIGHT", r, "BOTTOM")
        local b = CreateFrame("Frame", nil, c); b:SetPoint("TOPLEFT", r, "TOP"); b:SetPoint("BOTTOMRIGHT", r, "BOTTOMRIGHT")
        return a, b
    end
    local pts = { fill }
    for _ = 1, 3 do
        local nxt = {}
        for _, r in ipairs(pts) do local a, b = Halves(r); nxt[#nxt + 1] = a; nxt[#nxt + 1] = b end
        pts = nxt
    end
    s.puffs = {}
    s.red = { s.rGlow, s.rBody }
    for i, at in ipairs(pts) do
        local p = (2 * i - 1) / 16
        local crest = f.mirror and (9 - i) or i             -- 1 = nearest the crest
        local pf = { at = at, ti = CR.spread * (math.abs(p - 0.5) * 2) ^ (1 / 0.7),
            d = (i % 2 == 1) and 1 or -1, spin = (i % 2 == 0) and 1 or -1,
            sc = crest == 1 and 0.5 or crest == 2 and 0.8 or 1 }
        if i == 4 or i == 5 then pf.d = -pf.d * 0.4 end     -- the middle ones stay nearer
        local art1, art2 = (i % 2 == 0) and "cast_billow1" or "cast_billow2", (i % 2 == 0) and "cast_billow2" or "cast_billow1"
        pf.smoke = Spot(art1, "BORDER", 0, CR.size, CR.size)
        pf.red = Spot(art1, "OVERLAY", -7, CR.size, CR.size)
        pf.core = Spot(art2, "OVERLAY", -6, CR.size, CR.size)
        for _, tex in ipairs({ pf.smoke, pf.red, pf.core }) do tex:SetPoint("CENTER", at, "CENTER"); s.red[#s.red + 1] = tex end
        s.puffs[i] = pf
    end
    s.rTipL = Spot("cast_head", "OVERLAY", -4, 18, 14, "ADD")
    s.rTipL:SetPoint("CENTER", fL, "LEFT", 0, 0)
    s.rTipR = Spot("cast_head", "OVERLAY", -4, 18, 14, "ADD")
    s.rTipR:SetPoint("CENTER", fR, "RIGHT", 0, 0)
    s.rTipL:SetVertexColor(1, 0.5, 0.3); s.rTipR:SetVertexColor(1, 0.5, 0.3)
    s.red[#s.red + 1] = s.rTipL; s.red[#s.red + 1] = s.rTipR
    s.oldA = 1
    -- the spell's name over the crest end and the time left over the far end,
    -- in a thin line just above the flame, so the letters never cover it
    -- (user Dec 15 16:32 "with the white letters, the cast bar is hard to
    -- see", 16:38 picked B in mock/castbar_text_options.py)
    s.nameFS = c:CreateFontString(nil, "OVERLAY")
    s.nameFS:SetFontObject(CAST_FONT)
    s.nameFS:SetPoint("BOTTOM" .. near, c, "TOP" .. near, f.mirror and -4 or 4, 1.5)
    s.timeFS = c:CreateFontString(nil, "OVERLAY")
    s.timeFS:SetFontObject(CAST_FONT)
    s.timeFS:SetPoint("BOTTOM" .. far, c, "TOP" .. far, f.mirror and 4 or -4, 1.5)
    CastTint(s, SCHOOL_COLOR.physical)
    CastRedShow(s, false)
    c:SetScript("OnUpdate", function(_, dt) CastTick(s, dt) end)
    c:Hide()
    castStrips[f.unit] = s
    f.castStrip = s
    return s
end

-- What's the unit casting right now (a new target, or after a reload)?
local function CastCheck(unit)
    local s = castStrips[unit]
    if not s then return end
    CastStop(s)
    if UnitExists(unit) and not CastBegin(s, false) then CastBegin(s, true) end
end

local castEv = CreateFrame("Frame")
local function CastEvents()
    for _, e in ipairs({ "UNIT_SPELLCAST_START", "UNIT_SPELLCAST_STOP", "UNIT_SPELLCAST_FAILED",
        "UNIT_SPELLCAST_INTERRUPTED", "UNIT_SPELLCAST_DELAYED", "UNIT_SPELLCAST_CHANNEL_START",
        "UNIT_SPELLCAST_CHANNEL_UPDATE", "UNIT_SPELLCAST_CHANNEL_STOP" }) do
        if not (castEv.RegisterUnitEvent and pcall(castEv.RegisterUnitEvent, castEv, e, "player", "target")) then
            pcall(castEv.RegisterEvent, castEv, e)
        end
    end
    pcall(castEv.RegisterEvent, castEv, "PLAYER_TARGET_CHANGED")
end
castEv:SetScript("OnEvent", function(_, event, unit)
    if event == "PLAYER_TARGET_CHANGED" then CastCheck("target"); return end
    local s = castStrips[unit]
    if not s then return end
    if event == "UNIT_SPELLCAST_START" or event == "UNIT_SPELLCAST_DELAYED" then CastBegin(s, false)
    elseif event == "UNIT_SPELLCAST_CHANNEL_START" or event == "UNIT_SPELLCAST_CHANNEL_UPDATE" then CastBegin(s, true)
    elseif event == "UNIT_SPELLCAST_INTERRUPTED" then CastFinish(s, "interrupted")
    elseif event == "UNIT_SPELLCAST_FAILED" then if s.active and not s.channel then CastFinish(s, "failed") end
    elseif event == "UNIT_SPELLCAST_STOP" then if s.active and not s.channel and not s.ending then CastStopped(s) end
    elseif event == "UNIT_SPELLCAST_CHANNEL_STOP" then if s.active and s.channel and not s.ending then CastStopped(s) end
    end
end)

-- Blizzard's own cast bar under your character (the target's went with its frame).
local function HideBlizzardCastBar()
    if not db.castStrip or InCombatLockdown() then return end
    for _, n in ipairs({ "PlayerCastingBarFrame", "CastingBarFrame" }) do
        local b = _G[n]
        if b and not (b.IsForbidden and b:IsForbidden()) then
            pcall(b.UnregisterAllEvents, b)
            pcall(b.Hide, b)
            pcall(b.SetParent, b, hiddenParent)
        end
    end
end
Cast.Make, Cast.Events, Cast.Check, Cast.HideBlizzard = MakeCastStrip, CastEvents, CastCheck, HideBlizzardCastBar
end

-- ==========================================
-- MOVING (unlock)
-- ==========================================
local movers = {}
local movedSinceUnlock = false   -- yours, pet, target or target of target dragged since unlocking
local MOVE_LABEL = { player = "Your frame", pet = "Your pet's frame", target = "Target frame", tot = "Target of target", party = "Party frames" }
local SetLocked

-- Nudging (user, Dec 6: "really difficult to move by 5 px with a mouse"):
-- while unlocked, click a frame, then the arrow keys move it 1 pixel (Shift:
-- 10). The chosen frame gets a gold edge and shows where it sits.
local nudgeKey
local function OnePixel()
    local e = frames.player and frames.player:GetEffectiveScale() or 1
    if GetPhysicalScreenSize then
        local ok, _, h = pcall(GetPhysicalScreenSize)
        if ok and type(h) == "number" and h > 0 then return 768 / (h * e) end
    end
    return 1
end
local NUDGE = { UP = { 0, 1 }, DOWN = { 0, -1 }, LEFT = { -1, 0 }, RIGHT = { 1, 0 } }
local function ShowNudge(chosen)
    nudgeKey = chosen
    for k, mv in pairs(movers) do
        local on = (k == chosen)
        mv.goldEdge:SetShown(on)
        mv.posFS:SetShown(on)
        mv.hint:SetText(MOVE_LABEL[k] .. (on and " - arrow keys: 1 px, Shift: 10" or " - drag to move"))
        if mv.EnableKeyboard then mv:EnableKeyboard(on) end
    end
end
local function Nudge(key, f, dir)
    local d = NUDGE[dir]
    if not d or InCombatLockdown() then return false end
    local l, t = f:GetLeft(), f:GetTop()
    if not l then return false end
    local step = OnePixel() * (IsShiftKeyDown() and 10 or 1)
    db.pos = db.pos or {}
    db.pos[key] = { l + d[1] * step, t + d[2] * step }
    PlaceFrames()
    if key ~= "party" then movedSinceUnlock = true end
    return true
end

local function Mover(key, f)
    if movers[key] then return movers[key] end
    local m = CreateFrame("Frame", nil, UIParent)
    m:SetFrameStrata("DIALOG")
    m:SetAllPoints(f)
    m:EnableMouse(true)
    m:RegisterForDrag("LeftButton")
    local t = m:CreateTexture(nil, "OVERLAY")
    t:SetAllPoints(); t:SetColorTexture(0.3, 0.7, 1, 0.25)
    local fs = m:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    fs:SetPoint("CENTER", m, "CENTER", 0, 8); fs:SetText(MOVE_LABEL[key] .. " - drag to move")
    m.hint = fs
    -- chosen for the arrow keys: a gold edge, and where it sits (in pixels)
    local gold = CreateFrame("Frame", nil, m, "BackdropTemplate")
    gold:SetPoint("TOPLEFT", -1, 1); gold:SetPoint("BOTTOMRIGHT", 1, -1)
    if gold.SetBackdrop then
        gold:SetBackdrop({ edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        gold:SetBackdropBorderColor(1, 0.69, 0, 1)
    end
    gold:Hide()
    m.goldEdge = gold
    local pos = m:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    pos:SetPoint("BOTTOM", m, "TOP", 0, 3)
    pos:Hide()
    m.posFS = pos
    m:SetScript("OnUpdate", function(self)
        if not self.posFS:IsShown() then return end
        local l, t = f:GetLeft(), f:GetTop()
        if l then
            local px = OnePixel()
            self.posFS:SetText(string.format("|cffffb000x %d, y %d|r", math.floor(l / px + 0.5), math.floor(t / px + 0.5)))
        end
    end)
    m:SetScript("OnMouseDown", function(_, button) if button == "LeftButton" then ShowNudge(key) end end)
    if m.SetPropagateKeyboardInput then m:SetPropagateKeyboardInput(true) end
    m:SetScript("OnKeyDown", function(self, k)
        local used = (nudgeKey == key) and NUDGE[k] ~= nil and Nudge(key, f, k)
        if self.SetPropagateKeyboardInput and not InCombatLockdown() then
            self:SetPropagateKeyboardInput(not used)   -- other keys keep working
        end
    end)
    -- A Done button on each frame, so you never need a command to finish.
    local done = CreateFrame("Button", nil, m)
    done:SetSize(56, 18)
    done:SetPoint("TOP", fs, "BOTTOM", 0, -3)
    local bg = done:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints(); bg:SetColorTexture(0.07, 0.17, 0.32, 0.95)
    local edge = done:CreateTexture(nil, "BORDER")
    edge:SetPoint("TOPLEFT", -1, 1); edge:SetPoint("BOTTOMRIGHT", 1, -1)
    edge:SetColorTexture(1, 0.69, 0, 1)
    bg:SetDrawLayer("ARTWORK")
    local dt = done:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    dt:SetPoint("CENTER"); dt:SetText("Done")
    done:SetScript("OnClick", function() SetLocked(true); Print("Frames locked.") end)
    m:SetScript("OnDragStart", function()
        if InCombatLockdown() then return end
        f:SetMovable(true); f:StartMoving()
    end)
    m:SetScript("OnDragStop", function()
        f:StopMovingOrSizing()
        SavePos(f, key)
        PlaceFrames()
        if key ~= "party" then movedSinceUnlock = true end
    end)
    -- Right-click anywhere on the overlay also finishes.
    m:SetScript("OnMouseUp", function(_, button) if button == "RightButton" then SetLocked(true); Print("Frames locked.") end end)
    movers[key] = m
    return m
end

-- While moving, a frame with nobody in it (no pet, target or party member)
-- shows empty bars and no name, instead of blank white bars or stale data.
local function Placeholder(f)
    if UnitExists(f.unit) then return end
    f.nameFS:SetText(""); f.levelFS:SetText("")
    if f.badge and f.badge.text then f.badge.text:SetText("") end
    if f.classMedal then f.classMedal:Hide() end
    f.face:SetTexture(nil); f.face:Show()
    if f.model then f.model:Hide(); f.portraitBack:Hide() end
    THR.Crest3D(f, false)
    f.faceMode = nil
    for _, bar in ipairs(f.bars) do
        bar.sb:SetMinMaxValues(0, 1); bar.sb:SetValue(0)
        if bar.pctFS then bar.pctFS:SetText(""); bar.valFS:SetText("") end
    end
end

SetLocked = function(locked)
    if not locked and InCombatLockdown() then return end
    local wasUnlocked = db.locked == false
    db.locked = locked
    if not locked then
        movedSinceUnlock = false
        if lineBox then lineBox:Hide() end
    elseif wasUnlocked and movedSinceUnlock then
        movedSinceUnlock = false
        AskLineUp()
    end
    for key, f in pairs({ player = frames.player, pet = frames.pet, target = frames.target, tot = frames.targettarget, party = frames.party1 }) do
        local m = Mover(key, f)
        m:SetShown(not locked)
        -- While moving, show frames even without a pet or target (out of combat only).
        if not InCombatLockdown() then
            if not locked then
                UnregisterUnitWatch(f); f:Show(); Placeholder(f)
            else
                RegisterUnitWatch(f)
            end
        end
    end
    for i = 2, 4 do                    -- the rest of the party moves with the first
        local f = frames["party" .. i]
        if f and not InCombatLockdown() then
            if not locked then UnregisterUnitWatch(f); f:Show(); Placeholder(f) else RegisterUnitWatch(f) end
        end
    end
    if locked then nudgeKey = nil; for _, mv in pairs(movers) do mv.goldEdge:Hide(); mv.posFS:Hide(); if mv.EnableKeyboard then mv:EnableKeyboard(false) end end end
    if AetherFrames_OnLockChanged then AetherFrames_OnLockChanged(locked) end
end

-- ==========================================
-- SETUP
-- ==========================================
-- Numbers on the pet's resource bar, per character (Dec 2026): Auto is on for
-- warlocks (their demons run on mana) and off for everyone else, until you
-- choose on Your Character in AetherHub. Read when the frames are built.
local function MyGUID()
    local g = UnitGUID and UnitGUID("player")
    return (type(g) == "string" and g ~= "") and g or nil
end
local function PetPowerAuto() return UnitClass ~= nil and select(2, UnitClass("player")) == "WARLOCK" end
local function PetPowerChoice()
    local g = MyGUID()
    return g and type(db.petPowerBy) == "table" and db.petPowerBy[g] or nil
end
local function PetPower()
    local v = PetPowerChoice()
    if v == nil then return PetPowerAuto() end
    return v
end
local function SetPetPower(v)        -- nil = Auto
    local g = MyGUID()
    if not g then return end
    db.petPowerBy = type(db.petPowerBy) == "table" and db.petPowerBy or {}
    db.petPowerBy[g] = v
end
AetherFrames_PetPower = { Get = PetPower, Auto = PetPowerAuto, IsAuto = function() return PetPowerChoice() == nil end, Set = SetPetPower }

local function CreateAll()
    -- the old shared switch: a character that had it on keeps it
    if db.petPower ~= nil then
        if db.petPower and PetPowerChoice() == nil and not PetPowerAuto() then SetPetPower(true) end
        db.petPower = nil
    end
    local petPower = PetPower()
    local petSpec = {
        unit = "pet", art = petPower and "pet12" or "pet4", badge = "level", medal = "happy", S = 58, capW = 29 + 151, padTop = 2, nameH = 14, padBottom = 3,
        textInset = 45, padRight = 14, small = true,
        bars = { { kind = "health", h = 12, gap = 3, text = true },
                 { kind = "power", h = petPower and 12 or 4, gap = 2, text = petPower } },
    }
    Build("AetherFramesPlayer", {
        unit = "player", art = "player", badge = "level", S = 80, capW = 40 + 184, padTop = 3, nameH = 16, padBottom = 4,
        textInset = 56, padRight = 22,
        bars = { { kind = "health", h = 13, gap = 3, text = true },
                 { kind = "power", h = 13, gap = 3, text = true } },
    })
    Build("AetherFramesPet", petSpec)
    Build("AetherFramesTarget", {
        unit = "target", art = "player", badge = "level", mirror = true, S = 80, capW = 40 + 184, padTop = 3, nameH = 16, padBottom = 4,
        textInset = 56, padRight = 22,
        bars = { { kind = "health", h = 13, gap = 3, text = true },
                 { kind = "power", h = 13, gap = 3, text = true } },
    })

    if db.castStrip then Cast.Make(frames.player); Cast.Make(frames.target); Cast.Events() end

    -- Blizzard's target of target lives inside its (hidden) target frame, so
    -- it's gone too; this one takes its place.
    if db.tot then
        -- the same size and shape as your pet's frame: health with numbers,
        -- and its resource bar the same as your pet's (thin, or taller with
        -- its number when your pet shows numbers), so the two line up
        -- (user, Dec 6: 5 px off on a warlock)
        Build("AetherFramesTargetTarget", {
            unit = "targettarget", art = petPower and "pet12" or "pet4", badge = "level", mirror = true, S = 58,
            capW = 29 + 151, padTop = 2, nameH = 14, padBottom = 3, textInset = 45, padRight = 14, small = true,
            bars = { { kind = "health", h = 12, gap = 3, text = true },
                     { kind = "power", h = petPower and 12 or 4, gap = 2, text = petPower } },
        })
    end

    if db.party then
        for i = 1, 4 do
            local f = Build("AetherFramesParty" .. i, {
                unit = "party" .. i, art = "pet12", badge = "level", S = 58, capW = 29 + 151, padTop = 2, nameH = 14,
                padBottom = 3, textInset = 45, padRight = 14, small = true,
                bars = { { kind = "health", h = 12, gap = 3, text = true },
                         { kind = "power", h = 12, gap = 2, text = true } },
            })
            -- debuffs to the right of the capsule, edged in their type's color
            f.auras = MakeContainer("party" .. i, f, "party" .. i, { { filter = "HARMFUL", max = 4, edge = RED, dispel = true } },
                { w = 4 * 24, h = 20 + 14, size = 20, gap = 4, anchor = "TOPLEFT", growX = 1 })
            if f.auras then f.auras:SetPoint("TOPLEFT", f, "TOPLEFT", f.w + 2, -(f.capTop + 4)) end
        end
    end

    buffRow = CreateFrame("Frame", "AetherFramesBuffs", frames.player)
    buffRow:SetSize(MAX_BUFFS * 32, 24 + 14)
    targetRow = CreateFrame("Frame", "AetherFramesTargetAuras", frames.target)
    targetRow:SetSize(MAX_BUFFS * 32, 24 + 14)
    targetCont = MakeContainer("target", frames.target, "target",
        { { filter = "HARMFUL", max = MAX_BUFFS, edge = RED }, { filter = "HELPFUL", max = MAX_BUFFS, edge = BLUE } },
        { w = MAX_BUFFS * 32 - 8, h = 24 + 14, size = 24, gap = 8, anchor = "TOPRIGHT", growX = -1 })
    buffCont = MakeContainer("player", frames.player, "player",
        { { filter = "HELPFUL", max = MAX_BUFFS, edge = BLUE }, { filter = "HARMFUL", max = 5, edge = RED } },
        { w = MAX_BUFFS * 32 - 8, h = 24 + 14, size = 24, gap = 8, anchor = "TOPLEFT", growX = 1 })

    -- Shown with their unit (secure: works in combat).
    RegisterUnitWatch(frames.player)
    RegisterUnitWatch(frames.pet)
    RegisterUnitWatch(frames.target)
    if frames.targettarget then RegisterUnitWatch(frames.targettarget) end
    for i = 1, 4 do if frames["party" .. i] then RegisterUnitWatch(frames["party" .. i]) end end
    for _, f in pairs(frames) do
        f:HookScript("OnShow", function(self) self.faceMode = nil; UpdateAll(self); if self.unit == "player" or self.unit == "target" then UpdateBuffs() end end)
    end
end

local ev = CreateFrame("Frame")
local function Reg(e) pcall(ev.RegisterEvent, ev, e) end
Reg("ADDON_LOADED")
Reg("PLAYER_LOGIN")

local function UnitFrameFor(unit)
    return unit and frames[unit]
end

ev:SetScript("OnEvent", function(_, event, arg1, arg2, arg3, arg4)
    if event == "ADDON_LOADED" then
        if arg1 ~= ADDON then return end
        AetherFramesDB = AetherFramesDB or {}
        db = AetherFramesDB
        -- 1.24.0: frames stay solid; the old fade settings go (Dec 21)
        for _, k in ipairs({ "alpha", "combatAlpha", "fadeFaces", "aggroFade", "fade20" }) do db[k] = nil end
        for k, v in pairs(defaults) do if db[k] == nil then db[k] = v end end
        return
    end
    if event == "PLAYER_LOGIN" then
        if not db.enabled then return end
        RememberBlizzardSpots()
        CreateAll()
        HideBlizzard(); Cast.HideBlizzard(); AttachTotems()
        PlaceFrames()
        Cast.Check("player"); Cast.Check("target")
        -- Once: center the frames and line them up (1.7.0). After that they
        -- stay wherever you put them; /af center does it again.
        if not db.centered then
            local function Once() local ok, done = pcall(CenterFrames); if ok and done then db.centered = true end end
            if C_Timer and C_Timer.After then C_Timer.After(0, Once) else Once() end
        end
        for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "PLAYER_TARGET_CHANGED", "UNIT_PET", "UNIT_HEALTH",
            "UNIT_HEALTH_FREQUENT", "UNIT_MAXHEALTH", "UNIT_POWER_UPDATE", "UNIT_POWER_FREQUENT",
            "UNIT_MAXPOWER", "UNIT_DISPLAYPOWER", "UNIT_NAME_UPDATE", "UNIT_LEVEL", "UNIT_PORTRAIT_UPDATE",
            "UNIT_MODEL_CHANGED", "UNIT_AURA", "UNIT_HAPPINESS", "UNIT_FACTION", "UNIT_CLASSIFICATION_CHANGED",
            "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "GROUP_ROSTER_UPDATE", "UNIT_CONNECTION",
            "PARTY_MEMBER_ENABLE", "PARTY_MEMBER_DISABLE", "UNIT_TARGET", "UNIT_COMBAT" }) do Reg(e) end
        for _, f in pairs(frames) do UpdateAll(f) end
        UpdateBuffs(); UpdateHappiness()
        -- Always start locked: a reload in the middle of moving shouldn't
        -- leave every frame (even empty party frames) on screen.
        db.locked = true
        return
    end
    if not db or not db.enabled or not frames.player then return end
    if event == "PLAYER_ENTERING_WORLD" then
        HideBlizzard(); Cast.HideBlizzard(); AttachTotems()
        for _, f in pairs(frames) do f.noModel = nil; UpdateAll(f) end     -- a new place may have models
        UpdateBuffs(); UpdateHappiness()
    elseif event == "UNIT_COMBAT" then
        THR.LQ.Hit(frames[arg1], arg2, arg3)                   -- the blood sloshes, the target's too
        if arg1 ~= "target" and arg1 ~= "targettarget" then OnHit(frames[arg1], arg2, arg3, arg4) end
    elseif event == "PLAYER_TARGET_CHANGED" then
        UpdateAll(frames.target)
        UpdateAll(frames.targettarget)
        RefreshContainer(targetCont)
        UpdateTargetAuras()
    elseif event == "GROUP_ROSTER_UPDATE" then
        for i = 1, 4 do
            local f = frames["party" .. i]
            if f then UpdateAll(f); RefreshContainer(f.auras) end
        end
    elseif event == "UNIT_TARGET" then
        if arg1 == "target" then UpdateAll(frames.targettarget) end
    elseif event == "UNIT_PET" then
        if arg1 == "player" then UpdateAll(frames.pet); UpdateHappiness() end
    elseif event == "PLAYER_REGEN_DISABLED" then
        inCombat = true
    elseif event == "PLAYER_REGEN_ENABLED" then
        inCombat = false
        HideBlizzard(); Cast.HideBlizzard(); AttachTotems()
        PlaceFrames()
    elseif event == "UNIT_AURA" then
        if arg1 == "player" then UpdateBuffs() elseif arg1 == "target" then UpdateTargetAuras() end
    elseif event == "UNIT_HAPPINESS" then
        UpdateHappiness()
    else
        local f = UnitFrameFor(arg1)
        if not f then
            if arg1 == "pet" then f = frames.pet end
        end
        if not f or not f:IsShown() then return end
        if event == "UNIT_CONNECTION" or event:find("^PARTY_MEMBER") then UpdateAll(f)
        elseif event == "UNIT_FACTION" then UpdateInfo(f); UpdateHealth(f)   -- tagged by someone else, or not
        elseif event:find("HEALTH") then UpdateHealth(f)
        elseif event:find("POWER") then UpdatePower(f)
        elseif event == "UNIT_PORTRAIT_UPDATE" or event == "UNIT_MODEL_CHANGED" then SetFace(f, true)
        else UpdateInfo(f) end
        if arg1 == "pet" then UpdateHappiness() end
    end
end)

local tick, happyTick, totTick = 0, 0, 0
ev:SetScript("OnUpdate", function(_, dt)
    if not db or not frames.player then return end
    UpdateThreat(dt)                 -- every frame, so the pulse is smooth
    THR.Sky(dt)                      -- the storm clouds, and your pet's storm
    UpdateHits()
    THR.LQ.Update(dt)                -- the liquid bars and the combo gems
    tick = tick + dt
    if tick < 0.1 then return end
    tick = 0
    for _, f in pairs(frames) do
        if f:IsShown() then
            -- Solid, always (user Dec 21 13:04, "Everything stays solid"):
            -- a faded rim let the 3D model show through it, and threat has
            -- its own signal now (the rim and the target's gem).
            ApplyAlpha(f, 1)
            CheckModel(f)
            THR.CheckStorm(f)
            -- Party members out of range (about 40 yards) fade to half.
            if IsParty(f.unit) then
                local ok, inRange = pcall(UnitInRange, f.unit)
                local dim = THR.LQ.DIM
                f.canDim = false                               -- the liquid's fades follow (LQ.Alpha)
                if not ok or not UnitExists(f.unit) or Offline(f.unit) or not db.locked then f:SetAlpha(1)
                elseif f.SetAlphaFromBoolean then
                    if pcall(f.SetAlphaFromBoolean, f, inRange, 1, dim) then f.canDim, f.inRange = true, inRange else f:SetAlpha(1) end
                elseif not IsSecret(inRange) then f:SetAlpha(inRange == false and dim or 1); f.canDim, f.inRange = true, inRange end
            end
        end
    end
    UpdateTimers()
    UpdatePvP(frames.player); UpdatePvP(frames.target)   -- the time left counts down
    -- The game sends no health or power events for the target of target, so
    -- check it here: bars every tick, name, level and portrait twice a second.
    local tot = frames.targettarget
    if tot and tot:IsShown() and UnitExists("targettarget") then
        UpdateHealth(tot); UpdatePower(tot)
        totTick = totTick + 1
        if totTick >= 5 then totTick = 0; UpdateInfo(tot, true) end
    end
    happyTick = happyTick + 1
    if happyTick >= 10 then happyTick = 0; UpdateHappiness() end   -- once a second
end)

-- ==========================================
-- COMMANDS
-- ==========================================
local function OnOff(v) return v and "on" or "off" end

-- ==========================================
-- PET PORTRAIT POSE WINDOW (user Dec 16 07:28, B of mock/pet_pose_window.py)
-- ==========================================
-- Every animation your pet's model has, 9 live previews a page (each a
-- small portrait, same camera as the pet frame); click one to use it for
-- this pet. "Usual" is its own animation. /af portraits pose, or the Hub.
do
    local PER, COLS, CELL_W, CELL_H, MODEL = 9, 3, 150, 156, 112
    local win, list, page, cells = nil, {}, 1, {}
    local function Title()
        local name = Pose.PetName()
        return (name and (name .. "'s") or "Your pet's") .. " portrait pose"
    end
    local function ApplyToPortrait(id)
        local f = frames.pet
        if f and f.model and f.model.SetAnimation then pcall(f.model.SetAnimation, f.model, id or 0) end
    end
    local function Show(cell, id)
        cell.id = id
        cell.label:SetText(id == 0 and "Usual" or (Pose.NAMES[id] or ("#" .. id)))
        local m = cell.model
        m.wantAnim = id
        pcall(m.SetUnit, m, "pet")
        FitCamera(m, "pet")
        if m.SetAnimation then pcall(m.SetAnimation, m, id) end
        cell:Show()
    end
    local function Refresh()
        if not win then return end
        win.title:SetText(Title())
        local cur = Pose.Of("pet") or 0
        local pages = math.max(1, math.ceil(#list / PER))
        page = math.max(1, math.min(page, pages))
        for i, cell in ipairs(cells) do
            local id = list[(page - 1) * PER + i]
            if id then
                if cell.id ~= id or not cell:IsShown() then Show(cell, id) end
                local on = (id == cur)
                cell.sel:SetShown(on)
                if on then cell.label:SetTextColor(1, 0.84, 0.47) else cell.label:SetTextColor(0.92, 0.92, 0.92) end
            else
                cell.id = nil
                cell:Hide()
            end
        end
        win.pageText:SetText(pages > 1 and string.format("Page %d of %d", page, pages) or "")
        win.prev:SetShown(pages > 1); win.next:SetShown(pages > 1)
        win.prev:SetEnabled(page > 1); win.next:SetEnabled(page < pages)
    end
    -- the pet's animations: "Usual" (0) first, then the rest
    local function Load()
        list = {}
        local f = frames.pet
        local m = f and f.model
        local found = (m and m:IsShown()) and Pose.List(m) or {}
        list[1] = 0
        for _, id in ipairs(found) do if id ~= 0 then list[#list + 1] = id end end
        for _, cell in ipairs(cells) do cell.id = nil end
        win.empty:SetShown(#found == 0)
        if #found == 0 then
            win.empty:SetText(UnitExists("pet") and "Your pet needs a 3D portrait to try poses (Hub: Portraits, 3D)."
                or "Call your pet first.")
        end
    end
    local function Build()
        win = CreateFrame("Frame", "AetherFramesPose", UIParent, "BackdropTemplate")
        win:SetSize(COLS * CELL_W + 40, 3 * CELL_H + 120)
        win:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
        win:SetFrameStrata("DIALOG"); win:SetToplevel(true)
        win:SetMovable(true); win:SetClampedToScreen(true); win:EnableMouse(true)
        win:RegisterForDrag("LeftButton")
        win:SetScript("OnDragStart", win.StartMoving); win:SetScript("OnDragStop", win.StopMovingOrSizing)
        if win.SetBackdrop then
            win:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
            win:SetBackdropColor(0.05, 0.06, 0.09, 0.96); win:SetBackdropBorderColor(0.3, 0.65, 1, 0.8)
        end
        if AetherHub_Decorate then AetherHub_Decorate(win, 26) end
        if AetherHub_CloseButton then AetherHub_CloseButton(win) else
            local x = CreateFrame("Button", nil, win, "UIPanelCloseButton"); x:SetPoint("TOPRIGHT", -2, -2)
        end
        tinsert(UISpecialFrames, "AetherFramesPose")
        win.title = win:CreateFontString(nil, "OVERLAY", _G.AetherFontNormal and "AetherFontNormal" or "GameFontNormal")
        win.title:SetPoint("TOPLEFT", 12, -8)
        win.empty = win:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
        win.empty:SetPoint("CENTER")
        for i = 1, PER do
            local cell = CreateFrame("Button", nil, win)
            cell:SetSize(CELL_W - 10, CELL_H - 8)
            local col, row = (i - 1) % COLS, math.floor((i - 1) / COLS)
            cell:SetPoint("TOPLEFT", win, "TOPLEFT", 20 + col * CELL_W, -44 - row * CELL_H)
            local back = cell:CreateTexture(nil, "BACKGROUND")
            back:SetSize(MODEL, MODEL); back:SetPoint("TOP", 0, -4)
            back:SetTexture(ART .. "portrait_glow")
            back:SetVertexColor(0.3, 0.62, 0.95, 0.9)
            cell.sel = cell:CreateTexture(nil, "BORDER")
            cell.sel:SetSize(MODEL + 26, MODEL + 26); cell.sel:SetPoint("CENTER", back, "CENTER")
            cell.sel:SetTexture(ART .. "cast_head"); cell.sel:SetBlendMode("ADD")
            cell.sel:SetVertexColor(1, 0.69, 0)
            local okM, m = pcall(CreateFrame, "PlayerModel", nil, cell)
            if okM and m then
                m:SetSize(MODEL - 8, MODEL - 8); m:SetPoint("CENTER", back, "CENTER")
                if m.HasScript and m:HasScript("OnModelLoaded") then
                    m:SetScript("OnModelLoaded", function(self)
                        FitCamera(self, "pet")
                        if self.wantAnim and self.SetAnimation then pcall(self.SetAnimation, self, self.wantAnim) end
                    end)
                end
                if m.EnableMouse then m:EnableMouse(false) end
            end
            cell.model = m or CreateFrame("Frame", nil, cell)
            cell.label = cell:CreateFontString(nil, "OVERLAY", _G.AetherFontHighlight and "AetherFontHighlight" or "GameFontHighlight")
            cell.label:SetPoint("TOP", back, "BOTTOM", 0, -6)
            cell:SetScript("OnClick", function(self)
                if not self.id then return end
                Pose.Set("pet", self.id)
                ApplyToPortrait(self.id)
                Refresh()
            end)
            cell:SetScript("OnEnter", function(self) self.label:SetTextColor(1, 1, 1) end)
            cell:SetScript("OnLeave", function() Refresh() end)
            cells[i] = cell
        end
        local function Arrow(text, point, x, delta)
            local b = CreateFrame("Button", nil, win, "UIPanelButtonTemplate")
            b:SetSize(34, 22); b:SetText(text)
            b:SetPoint(point, win, point, x, 12)
            b:SetScript("OnClick", function() page = page + delta; Refresh() end)
            return b
        end
        win.prev = Arrow("<", "BOTTOMLEFT", 16, -1)
        win.next = Arrow(">", "BOTTOMRIGHT", -16, 1)
        win.pageText = win:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        win.pageText:SetPoint("BOTTOM", win, "BOTTOM", 0, 16)
        local hint = win:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        hint:SetPoint("BOTTOM", win, "BOTTOM", 0, 40)
        hint:SetTextColor(0.6, 0.62, 0.68)
        hint:SetText("Click one to use it for this pet. Each pet keeps its own.")
        win:RegisterEvent("UNIT_PET")
        win:SetScript("OnEvent", function(_, _, unit)
            if unit == "player" and win:IsShown() then page = 1; Load(); Refresh() end
        end)
        win:Hide()
    end
    -- open (or close) the window
    function AetherFrames_PoseWindow()
        if not win then Build() end
        if win:IsShown() then win:Hide() return end
        page = 1
        win:Show()
        Load()
        Refresh()
    end
    AetherFrames_PoseTest = { Cells = function() return cells end, Window = function() return win end,
        List = function() return list end, Page = function() return page end }
end

SLASH_AETHERFRAMES1, SLASH_AETHERFRAMES2 = "/aetherframes", "/af"
SlashCmdList["AETHERFRAMES"] = function(input)
    if not db then return end
    local cmd, val = strsplit(" ", strlower(strtrim(input or "")), 2)
    if cmd == "petreset" then
        if db.pos then db.pos.pet = nil end
        if frames.player then PlaceFrames() end
        Print("Your pet's frame is back under yours.")
    elseif cmd == "mybuffs" then
        db.myBuffs = (val == "on")
        if frames.player then UpdateBuffs() end
        Print("Your buffs in your frame: " .. OnOff(db.myBuffs) .. (db.myBuffs and "" or " (Blizzard shows them top right)"))
    elseif cmd == "liquid" then
        db.liquidBars = (val ~= "off")
        for _, f in pairs(frames) do UpdateAll(f) end
        Print("Liquid bars: " .. OnOff(db.liquidBars) .. (db.liquidBars and "" or " (plain bars)"))
    elseif cmd == "badge" then
        db.mobBadge = (val ~= "off")
        UpdateAll(frames.target)
        Print("Badge and quest colors by your target's name: " .. OnOff(db.mobBadge) .. (db.mobBadge and "" or " (the name says hostile or not)"))
    elseif cmd == "pvp" then
        db.pvp = (val ~= "off")
        UpdatePvP(frames.player); UpdatePvP(frames.target)
        Print("PvP swords and time left: " .. OnOff(db.pvp))
    elseif cmd == "pvptest" then
        if not frames.player then return end
        local on = AetherFrames_PvPTest()
        Print(on and "PvP swords test: a 5:00 countdown by your frame, no flag. /af pvptest again stops it."
                 or "PvP swords test stopped.")
    elseif cmd == "threat" then
        db.threat = (val ~= "off")
        Print("Threat on the rims and the target's hex: " .. OnOff(db.threat))
    elseif cmd == "auras" then
        -- What the game hands us, so a problem can be pinned down from one paste.
        local function Show(v)
            if IsSecret(v) then return "hidden" end
            if v == nil then return "-" end
            if type(v) == "number" then return string.format("%.1f", v) end
            return tostring(v)
        end
        local function Has(t, k) return (t and t[k]) and "yes" or "no" end
        local cd = buffIcons[1] and buffIcons[1].cd
        Print("Aura check. APIs: GetUnitAuras " .. Has(C_UnitAuras, "GetUnitAuras")
            .. ", ByIndex " .. Has(C_UnitAuras, "GetAuraDataByIndex")
            .. ", GetAuraDuration " .. Has(C_UnitAuras, "GetAuraDuration")
            .. ", StackText " .. Has(C_UnitAuras, "GetAuraApplicationDisplayCount")
            .. ", countdown " .. (cd and (Has(cd, "SetCooldownFromDurationObject") .. "/" .. Has(cd, "SetCooldownFromExpirationTime")) or "?")
            .. ", combat " .. ((inCombat or InCombatLockdown()) and "yes" or "no"))
        for _, q in ipairs({ { "player", "HELPFUL" }, { "player", "HARMFUL" }, { "target", "HARMFUL" }, { "target", "HELPFUL" } }) do
            lastAuraError = nil
            local list = ReadAuras(q[1], q[2], 40)
            print(string.format("  %s %s: %d (via %s)%s", q[1], q[2], #list, tostring(lastAuraSource),
                lastAuraError and ("  problem: " .. lastAuraError) or ""))
            for i, a in ipairs(list) do
                if i > 6 then print("    ..."); break end
                local d = a.data
                print("    " .. i .. ". " .. Show(d.name) .. "  duration " .. Show(d.duration)
                    .. "  ends " .. Show(d.expirationTime) .. "  stacks " .. Show(d.applications))
            end
        end
        local tf = _G.TotemFrame
        print("  hawk/totem strip: " .. (tf and ("found, " .. (tf:GetParent() == frames.player and "under your frame" or "elsewhere")
            .. ", " .. (tf:IsShown() and "showing" or "hidden")) or "not found"))
        if GetTotemInfo then
            for slot = 1, (MAX_TOTEMS or 4) do
                local ok, have, name, _, dur = pcall(GetTotemInfo, slot)
                if ok then print("    slot " .. slot .. ": " .. Show(have) .. "  " .. Show(name) .. "  " .. Show(dur)) end
            end
        end
        local ways = {}
        for i, b in ipairs(buffIcons) do if b:IsShown() then ways[#ways + 1] = i .. ":" .. tostring(b.timerWay) end end
        local tw = {}
        for i, b in ipairs(targetIcons) do if b:IsShown() then tw[#tw + 1] = i .. ":" .. tostring(b.timerWay) end end
        print("  target row: " .. (targetRow and (targetRow:IsShown() and "showing" or "hidden") or "missing")
            .. ", icons " .. #tw .. (#tw > 0 and ("  " .. table.concat(tw, ", ")) or ""))
        print("  your icons shown: " .. #ways .. (#ways > 0 and ("  timers " .. table.concat(ways, ", ")) or ""))
        local function T(u, m)
            if not UnitThreatSituation then return "-" end
            local ok, v
            if m then ok, v = pcall(UnitThreatSituation, u, m) else ok, v = pcall(UnitThreatSituation, u) end
            return ok and Show(v) or "error"
        end
        local okH, hv = pcall(PetHappiness)
        print("  threat: you " .. T("player") .. ", on target " .. T("player", "target") .. ", pet " .. T("pet")
            .. "  | threat " .. tostring(frames.player and frames.player.threatState) .. "/" .. tostring(frames.pet and frames.pet.threatState)
            .. "  | pet happiness " .. (okH and Show(hv) or "error") .. "  | curves " .. (Curves() and Curves().happy[1] and "yes" or "no"))
        if lastGlowError then print("  glow problem: " .. lastGlowError) end
        local function CS(c)
            if not c then return "not used" end
            local ok, v = pcall(c.IsShown, c)
            if not ok or IsSecret(v) then return "in use" end
            return v and "showing" or "hidden"
        end
        print("  game-drawn aura rows: target " .. CS(targetCont) .. ", yours " .. CS(buffCont)
            .. ", party " .. CS(frames.party1 and frames.party1.auras)
            .. (lastContainerError and ("  problem: " .. lastContainerError) or ""))
        local function AG(k)
            local f = frames[k]
            if not f then return nil end
            local v = f.threatLevel
            return k .. " " .. (IsSecret(v) and "hidden" or tostring(v)) .. " " .. tostring(f.threatState)
        end
        local ag = {}
        for _, k in ipairs({ "player", "pet", "party1", "party2", "party3", "party4" }) do ag[#ag + 1] = AG(k) end
        print("  threat (level state): " .. table.concat(ag, ", "))
        print("  portraits (" .. (db.portrait3d and "3d" or "2d") .. (portraitTest and ", test" or "") .. "):")
        for _, k in ipairs({ "player", "pet", "target", "targettarget" }) do
            if frames[k] then print("    " .. PortraitReport(frames[k])) end
        end
        print("  now " .. string.format("%.1f", GetTime()) .. "; last problem: " .. tostring(lastAuraError or "none"))
    elseif cmd == "buffs" then
        db.buffs = (val ~= "off")
        if frames.player then UpdateBuffs(); PlaceFrames() end
        Print("Buff row: " .. OnOff(db.buffs))
    elseif cmd == "party" then
        db.party = (val ~= "off")
        Print("Party frames: " .. OnOff(db.party) .. " (type /reload to apply)")
    elseif cmd == "tot" then
        db.tot = (val ~= "off")
        Print("Target of target: " .. OnOff(db.tot) .. " (type /reload to apply)")
    elseif cmd == "petpower" then
        if val == "auto" then SetPetPower(nil) else SetPetPower(val == "on") end
        Print("Numbers on the pet's resource bar: " .. OnOff(PetPower()) .. (val == "auto" and " (Auto)" or "") .. " (type /reload to apply)")
    elseif cmd == "scale" and tonumber(val) then
        db.scale = math.max(0.6, math.min(1.6, tonumber(val)))
        if frames.player then PlaceFrames() end
        Print("Frame size " .. math.floor(db.scale * 100 + 0.5) .. "%")
    elseif cmd == "unlock" or cmd == "move" then
        if InCombatLockdown() then Print("Frames can't be moved in combat."); return end
        if frames.player then SetLocked(false) end
        Print("Drag any frame, then click Done on it (or right-click it).")
    elseif cmd == "lock" then
        if frames.player then SetLocked(true) end
        Print("Frames locked.")
    elseif cmd == "levelglow" then
        db.levelGlow = (val ~= "off")
        if frames.target and UnitExists("target") then UpdateInfo(frames.target) end
        Print("Color the clouds behind an enemy's portrait by its level: " .. OnOff(db.levelGlow))
    elseif cmd == "rareglow" then
        db.rareGlow = (val ~= "off")
        for _, u in ipairs(THR.MARKED) do if frames[u] and UnitExists(u) then UpdateInfo(frames[u]) end end
        Print("Glowing star on rare mobs' skulls: " .. OnOff(db.rareGlow))
    elseif cmd == "petstorm" then
        if val == "test" then
            local f = frames.pet
            if not (f and f:IsShown() and f.storm) then Print("Call your pet first: the storm plays in its portrait."); return end
            f.stormTest = GetTime() + 10
            Print("Storm wings test: 10 seconds in your pet's portrait. Your pet is fine.")
        else
            db.petStorm = (val ~= "off")
            Print("Storm wings when your pet dies: " .. OnOff(db.petStorm))
        end
    elseif cmd == "classglow" then
        db.classGlow = (val ~= "off")
        for _, f in pairs(frames) do if UnitExists(f.unit) then UpdateInfo(f) end end
        Print("Clouds behind players and friendly NPCs in their class color: " .. OnOff(db.classGlow))
    elseif cmd == "hits" then
        db.hitGlow = (val ~= "off")
        Print("Red flash when you, your pet or the party take a hit: " .. OnOff(db.hitGlow))
    elseif cmd == "cast" then
        db.castStrip = (val ~= "off")
        Print("Flame cast bar over your frame and your target's: " .. OnOff(db.castStrip) .. " (/reload to apply"
            .. (db.castStrip and ")" or "; Blizzard's cast bar comes back)"))
    elseif cmd == "hitnumbers" then
        db.hitNumbers = (val == "on")
        Print("Damage numbers over the portraits: " .. OnOff(db.hitNumbers))
    elseif cmd == "portraits" and val and val:match("^pose") then
        -- /af portraits pose [who] next|prev|<id>|off: try the model's animations
        local words = {}
        for w in val:gmatch("%S+") do words[#words + 1] = w end
        table.remove(words, 1)
        local GROUPS = { player = "player", pet = "pet", target = "target", tot = "targettarget", party = "party1" }
        local who = "pet"
        if words[1] and GROUPS[words[1]] then who = table.remove(words, 1) end
        local f = frames[GROUPS[who]]
        local m = f and f.model
        if not (m and m:IsShown()) then
            Print("No 3D portrait showing for " .. who .. " right now.")
            return
        end
        if #words == 0 and who == "pet" and AetherFrames_PoseWindow then AetherFrames_PoseWindow() return end
        local list = Pose.List(m)
        if #list == 0 then Print("The game won't say which animations this model has.") return end
        local cur = Pose.Of(GROUPS[who]) or 0
        local at = 1
        for i, id in ipairs(list) do if id == cur then at = i end end
        local arg = (words[1] or "next"):lower()
        local pick
        if arg == "off" or arg == "reset" then pick = nil
        elseif arg == "next" then pick = list[at % #list + 1]
        elseif arg == "prev" then pick = list[(at - 2) % #list + 1]
        elseif tonumber(arg) then
            pick = tonumber(arg)
            local ok = false
            for _, id in ipairs(list) do if id == pick then ok = true end end
            if not ok then Print("This model has no animation " .. pick .. ".") return end
        else
            Print("Try: /af portraits pose next, /af portraits pose prev, /af portraits pose 71, /af portraits pose off "
                .. "(add player, target, tot or party after pose for those portraits).")
            return
        end
        Pose.Set(GROUPS[who], pick)
        if m.SetAnimation then pcall(m.SetAnimation, m, pick or 0) end
        if pick then
            local n = 1
            for i, id in ipairs(list) do if id == pick then n = i end end
            Print(string.format("%s portrait: animation %d (%s), %d of %d. /af portraits pose next for another, "
                .. "pose off for the usual.", who, pick, Pose.NAMES[pick] or "no name", n, #list))
        else
            Print(who .. " portrait: back to its usual animation.")
        end
    elseif cmd == "portraits" and val and (val:match("^zoom") or val:match("^shift") or val:match("^tune")) then
        -- Live tuning: /af portraits zoom [who] 1.3, shift [who] x y, tune, tune reset
        local words = {}
        for w in val:gmatch("%S+") do words[#words + 1] = w end
        local what = table.remove(words, 1)
        local GROUPS = { all = true, player = true, pet = true, target = true, tot = true, party = true }
        local who = "all"
        if words[1] and GROUPS[words[1]] then who = table.remove(words, 1) end
        db.portraitTune = db.portraitTune or {}
        local t = db.portraitTune
        if what == "zoom" and tonumber(words[1]) then
            t[who] = t[who] or {}
            t[who].zoom = math.max(0.5, math.min(3, tonumber(words[1])))
        elseif what == "shift" and tonumber(words[1]) and tonumber(words[2]) then
            t[who] = t[who] or {}
            t[who].x = math.max(-30, math.min(30, tonumber(words[1])))
            t[who].y = math.max(-30, math.min(30, tonumber(words[2])))
        elseif what == "tune" and words[1] == "reset" then
            db.portraitTune = nil
        elseif what ~= "tune" then
            Print("Try: /af portraits zoom 1.3, /af portraits zoom pet 1.5, /af portraits shift 0 -2, "
                .. "/af portraits shift pet 2 0, /af portraits tune (see them), /af portraits tune reset.")
            return
        end
        for _, f in pairs(frames) do if f.model then FitCamera(f.model, f.unit) end end
        local function Show(g)
            local zoom = Tune(g == "tot" and "targettarget" or (g == "party" and "party1" or g), "zoom") or CAM[g] or 1
            local x = Tune(g == "tot" and "targettarget" or (g == "party" and "party1" or g), "x") or 0
            local y = Tune(g == "tot" and "targettarget" or (g == "party" and "party1" or g), "y") or 0
            return string.format("%s zoom %.2f shift %g %g", g, zoom, x, y)
        end
        Print("Portraits: " .. Show("player") .. "; " .. Show("pet") .. "; " .. Show("target") .. "; "
            .. Show("tot") .. "; " .. Show("party"))
    elseif cmd == "portraits" then
        portraitTest = (val == "test")
        if portraitTest then Print("Portrait test: 3D on every frame with no fallbacks, until /reload or /af portraits 3d.") end
        db.portrait3d = (val ~= "2d" and val ~= "off")
        for _, f in pairs(frames) do
            f.faceMode = nil
            if UnitExists(f.unit) then SetFace(f, true) end
        end
        Print("Portraits: " .. (db.portrait3d and "3D, on storm clouds" or "flat (the game's own)"))
    elseif cmd == "lineup" then
        local center = (val == "center" or val == "centre")
        local ok, why = LineUp(center)
        if ok and lineBox then lineBox:Hide() end
        Print(ok and (center and "Frames lined up and centered." or "Frames lined up.") or why)
    elseif cmd == "center" or cmd == "centre" then
        local ok, why = CenterFrames()
        Print(ok and "Frames centered and lined up." or why)
    elseif cmd == "defaults" then
        -- every setting back to how it started; where the frames sit is kept
        for k, v in pairs(defaults) do if k ~= "locked" then db[k] = v end end
        db.portraitTune = nil
        Print("Settings back to their defaults (positions kept). Type /reload to apply.")
    elseif cmd == "reset" then
        db.pos = nil
        Print("Positions reset to where Blizzard's frames sit. Type /reload to apply.")
    elseif cmd == "on" or cmd == "off" then
        db.enabled = (cmd == "on")
        Print("AetherFrames " .. (db.enabled and "on" or "off (Blizzard's frames come back)") .. ". Type /reload to apply.")
    else
        Print("commands:")
        print("  /af buffs on|off     buff row (now " .. OnOff(db.buffs) .. ")")
        print("  /af mybuffs on|off   your own buffs in your frame too (now " .. OnOff(db.myBuffs) .. ")")
        print("  /af badge on|off     how your target feels about you, by its name (now " .. OnOff(db.mobBadge ~= false) .. ")")
        print("  /af liquid on|off    liquid health and power bars (now " .. OnOff(db.liquidBars ~= false) .. ")")
        print("  /af levelglow on|off the clouds behind an enemy target take its level color (now " .. OnOff(db.levelGlow ~= false) .. ")")
        print("  /af classglow on|off players and friendly NPCs get their class color behind the portrait (now " .. OnOff(db.classGlow ~= false) .. ")")
        print("  /af petstorm on|off|test  storm wings in your pet's portrait when it dies (now " .. OnOff(db.petStorm ~= false) .. ")")
        print("  /af hits on|off      red flash around a crest when that unit is hit (now " .. OnOff(db.hitGlow ~= false) .. ")")
        print("  /af cast on|off  a flame over your frame and your target's while casting, in the spell's color (now " .. OnOff(db.castStrip ~= false) .. "; reload)")
        print("  /af hitnumbers on|off  the damage floating over the portrait (now " .. OnOff(db.hitNumbers) .. ")")
        print("  /af threat on|off    threat on the rims and the target's hex (now " .. OnOff(db.threat) .. ")")
        print("  /af pvp on|off       the flame swords by your frame while PvP flagged, with the time left (now " .. OnOff(db.pvp) .. ")")
        print("  /af pvptest          show the PvP swords with a 5:00 countdown, no flag (again to stop)")
        print("  /af auras            report what the game says about your auras")
        print("  /af petpower on|off|auto  numbers on the pet's resource bar (now " .. OnOff(PetPower()) .. ")")
        print("  /af party on|off     party frames in the Aether look (now " .. OnOff(db.party) .. ")")
        print("  /af tot on|off       target of target under the target frame (now " .. OnOff(db.tot) .. ")")
        print("  /af scale 0.6-1.6    frame size (now " .. db.scale .. ")")
        print("  /af unlock | lock    move the frames (or Move Frames & Meter at the bottom of AetherHub; Done to finish)")
        print("  /af portraits 3d|2d  live 3D portraits on storm clouds, or the game's flat ones (now " .. (db.portrait3d and "3d" or "2d") .. ")")
        print("  /af portraits zoom [who] 0.5-3 | shift [who] x y | tune [reset]   fit the 3D faces (who: all, player, pet, target, tot, party)")
        print("  /af lineup [center]  line up your, your pet's and your target's frames where they are (and center them)")
        print("  /af center           center your, your pet's and your target's frames, lined up")
        print("  /af petreset         put your pet's frame back under yours")
        print("  /af reset            back to Blizzard's spots")
        print("  /af defaults         every setting back to its default (positions kept)")
        print("  /af on | off         use AetherFrames or Blizzard's frames")
    end
end
