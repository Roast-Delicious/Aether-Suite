-- AetherPathfinder: your arrow on the minimap and the world map, drawn above
-- the NPC icons.
--
-- (User, Dec 27 03:15-07:18.) Main NPC icons stay bright on their spots, so
-- they covered the game's arrow, which addons can't move, hide, or change in
-- Forever. This one covers it: solid black, its edge lit by a bolt of
-- lightning that circles it, green at the head, blue behind, then dark. Art:
-- AetherHub/Media/pf_arrow.tga (tools/gen_lightning_arrow.py), an 8 x 8 sheet
-- of 64 frames, the arrow pointing up. It's turned with texture coordinates.
-- Where the game won't say which way you face (dungeons), it hides and the
-- game's own arrow shows.
--
-- World map (Dec 27 09:05: "world map got no love?"; 10:08: "a bit smaller"):
-- the same arrow at the same size. The game's own arrow there is bigger, but
-- it can be made see-through: after each of its updates we set only your
-- icon's opacity to 0. That's a call to the game, not a change to the map's
-- own data (which would later block the map in combat), and the game undoes it
-- by itself the moment we stop.

local SPAN, SEEN = 1 / 2.1, 1 / 1.42 -- the arrow's share of a frame; the frame's share on screen
local FRAMES, LAP_FRAMES, GRID = 64, 32, 8
local HALF = SEEN / GRID / 2        -- half of what's shown, in texture units
local sin, cos, floor = math.sin, math.cos, math.floor

local function Secret(v) return issecretvalue ~= nil and issecretvalue(v) end

-- An arrow 'length' UI units long, tip to tail.
local function Make(parent, length, file)
    local f = CreateFrame("Frame", nil, parent)
    f:SetSize(length / SPAN * SEEN, length / SPAN * SEEN)
    f:EnableMouse(false)
    f.tex = f:CreateTexture(nil, "OVERLAY")
    f.tex:SetAllPoints(f)
    f.tex:SetTexture("Interface\\AddOns\\AetherHub\\Media\\" .. file)
    f.tex:Hide()
    f.phase, f.on = 0, false
    return f
end

local function Show(f, v)
    if v == f.on then return end
    f.on, f.frame = v, nil
    f.tex:SetShown(v)
end

-- Which way you face, or nil when the game won't say.
local function Facing()
    local v = GetPlayerFacing and GetPlayerFacing()
    if v == nil or Secret(v) then return nil end
    return v
end

-- The next moment of the lightning, turned to 'facing'. Runs every frame, so
-- it makes nothing new and touches the texture only when something changed.
local function Draw(f, elapsed, facing, lap)
    f.phase = (f.phase + elapsed * LAP_FRAMES / (lap or 1.3)) % FRAMES
    local n = floor(f.phase)
    Show(f, true)
    if n == f.frame and facing == f.facing then return end
    f.frame, f.facing = n, facing
    local u, v = (n % GRID + 0.5) / GRID, (floor(n / GRID) + 0.5) / GRID
    local c, s = cos(facing) * HALF, sin(facing) * HALF
    f.tex:SetTexCoord(u - c + s, v - s - c,  u - c - s, v - s + c,  u + c + s, v + s - c,  u + c - s, v + s + c)
end

-- ---------- minimap
local mini = Make(Minimap, 18, "pf_arrow.tga")
mini:SetPoint("CENTER", Minimap, "CENTER", 0, 0)
local rotates, checkIn = false, 0
mini:SetScript("OnUpdate", function(self, elapsed)
    local db = AetherPathfinderDB
    if not db or db.arrow == false then Show(self, false); return end
    checkIn = checkIn - elapsed
    if checkIn <= 0 then
        checkIn = 0.5
        rotates = GetCVar("rotateMinimap") == "1"
        self:SetFrameLevel(Minimap:GetFrameLevel() + 8)   -- over the icons (+5 to +7), under the buttons (+9)
    end
    local facing = Facing()
    if not facing then Show(self, false); return end
    Draw(self, elapsed, rotates and 0 or facing, db.arrowLap)   -- a rotating map turns instead; you point up
end)

-- ---------- world map (only runs while it's open)
local world, scroll, canvas
local theirs, lookIn = nil, 0       -- the game's own pin for you and your group
local lastMap, lastX, lastY, lastScale, lastW, atX, atY

-- The game's pin, found by its template; nothing is ever written to it.
local function FindTheirs()
    for _, child in ipairs({ canvas:GetChildren() }) do
        if child.pinTemplate == "GroupMembersPinTemplate" then return child end
    end
end

-- When the map opens, zooms, or resizes, the game builds its arrow again, and
-- the see-through only takes one frame later (his 10:24 clip: silver flashed
-- while zooming). So its whole layer, your group's dots included, is hidden
-- for those frames.
local hideFor, hidden, builtScale, builtW = 2, false, nil, nil
local function Rebuilt() hideFor = 2 end
local function HideTheirs(pin)
    if not world.on then
        if hidden then hidden = false; pin:SetAlpha(1) end
        return
    end
    pin:SetUnitColor("player", 1, 1, 1, 0)
    local scale, w = scroll:GetCanvasScale(), canvas:GetWidth()
    if scale ~= builtScale or w ~= builtW then builtScale, builtW, hideFor = scale, w, 2 end
    if hideFor > 0 then
        hideFor, hidden = hideFor - 1, true
        pin:SetAlpha(0)
    elseif hidden then
        hidden = false
        pin:SetAlpha(1)
    end
end

-- Where you are on this map (0 to 1), asked again only after you moved.
local function Place(mapID)
    local x, y = UnitPosition("player")
    if x == nil or Secret(x) then lastMap = nil; return nil end      -- dungeons
    if mapID ~= lastMap or x ~= lastX or y ~= lastY then
        local pos = C_Map.GetPlayerMapPosition(mapID, "player")
        atX, atY = nil, nil
        if pos then atX, atY = pos:GetXY() end
        if Secret(atX) then atX = nil end
        lastMap, lastX, lastY, lastScale = mapID, x, y, nil
    end
    return atX
end

local function WorldUpdate(self, elapsed)
    local db = AetherPathfinderDB
    if not db or db.arrow == false then Show(self, false); return end
    lookIn = lookIn - elapsed
    if lookIn <= 0 then
        lookIn = 0.5
        if not theirs then
            theirs = FindTheirs()
            -- runs right after the game's own update, which turns it back on
            if theirs then
                theirs:HookScript("OnUpdate", HideTheirs)
                theirs:HookScript("OnShow", Rebuilt)
                theirs:HookScript("OnEvent", Rebuilt)       -- your group changed
            end
        end
        if theirs then self:SetFrameLevel(theirs:GetFrameLevel() + 1) end
    end
    local mapID = WorldMapFrame:GetMapID()
    local facing = Facing()
    -- the game hides its own arrow on some maps; so do we
    if not (theirs and theirs:IsShown() and mapID and facing and Place(mapID)) or (atX == 0 and atY == 0) then Show(self, false); return end
    local scale, w = scroll:GetCanvasScale(), canvas:GetWidth()
    if scale ~= lastScale or w ~= lastW then
        lastScale, lastW = scale, w
        self:SetScale(1 / scale)                 -- the same size at any zoom
        self:ClearAllPoints()
        self:SetPoint("CENTER", canvas, "TOPLEFT", atX * w * scale, -atY * canvas:GetHeight() * scale)
    end
    Draw(self, elapsed, facing, db.arrowLap)
end

-- The world map can load after us, so wait for it.
local wait = CreateFrame("Frame")
wait:RegisterEvent("PLAYER_LOGIN")
wait:RegisterEvent("ADDON_LOADED")
wait:SetScript("OnEvent", function(self)
    scroll = WorldMapFrame and WorldMapFrame.ScrollContainer
    canvas = scroll and scroll.Child
    if not canvas then return end
    self:UnregisterAllEvents()
    world = Make(canvas, 18, "pf_arrow.tga")
    world.isAetherPin = true        -- our icons skip it when they look for room and levels
    world:SetScript("OnUpdate", WorldUpdate)
end)
