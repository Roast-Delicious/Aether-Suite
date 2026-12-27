-- AetherPathfinder: your arrow on the minimap, drawn above the NPC icons.
--
-- (User, Dec 27 03:15-07:18.) Main NPC icons stay bright on their spots, so
-- they covered the game's arrow, which addons can't move, hide, or change in
-- Forever. This one covers it: solid black, its edge lit by a bolt of
-- lightning that circles it, green at the head, blue behind, then dark. Art:
-- AetherHub/Media/pf_arrow.tga (tools/gen_lightning_arrow.py), an 8 x 8 sheet
-- of 64 frames, the arrow pointing up. It's turned with texture coordinates.
-- Where the game won't say which way you face (dungeons), it hides and the
-- game's own arrow shows.

local LENGTH = 18                   -- the arrow, tip to tail, in UI units
local SPAN, SEEN = 1 / 2.1, 1 / 1.42 -- the arrow's share of a frame; the frame's share on screen
local FRAMES, LAP_FRAMES, GRID = 64, 32, 8
local HALF = SEEN / GRID / 2        -- half of what's shown, in texture units
local sin, cos, floor = math.sin, math.cos, math.floor

local holder = CreateFrame("Frame", nil, Minimap)
holder:SetSize(LENGTH / SPAN * SEEN, LENGTH / SPAN * SEEN)
holder:SetPoint("CENTER", Minimap, "CENTER", 0, 0)
holder:EnableMouse(false)
local tex = holder:CreateTexture(nil, "OVERLAY")
tex:SetAllPoints(holder)
tex:SetTexture("Interface\\AddOns\\AetherHub\\Media\\pf_arrow.tga")
tex:Hide()

local phase, shown, lastFrame, lastFacing, rotates, checkIn = 0, false, nil, nil, false, 0

local function Show(v)
    if v == shown then return end
    shown = v
    tex:SetShown(v)
    lastFrame = nil
end

-- Every frame, so it turns with the game's arrow under it. Nothing is made
-- here (no garbage), and the texture is only touched when something changed.
local function Update(_, elapsed)
    local db = AetherPathfinderDB
    if not db or db.arrow == false then Show(false); return end
    checkIn = checkIn - elapsed
    if checkIn <= 0 then
        checkIn = 0.5
        rotates = GetCVar("rotateMinimap") == "1"
        holder:SetFrameLevel(Minimap:GetFrameLevel() + 8)   -- over the icons (+5 to +7), under the buttons (+9)
    end
    local facing = GetPlayerFacing and GetPlayerFacing()
    if facing == nil or (issecretvalue and issecretvalue(facing)) then Show(false); return end
    if rotates then facing = 0 end      -- the map turns instead; you always point up
    phase = (phase + elapsed * LAP_FRAMES / (db.arrowLap or 1.3)) % FRAMES
    local f = floor(phase)
    Show(true)
    if f == lastFrame and facing == lastFacing then return end
    lastFrame, lastFacing = f, facing
    local u, v = (f % GRID + 0.5) / GRID, (floor(f / GRID) + 0.5) / GRID
    local c, s = cos(facing) * HALF, sin(facing) * HALF
    tex:SetTexCoord(u - c + s, v - s - c,  u - c - s, v - s + c,  u + c + s, v + s - c,  u + c - s, v + s + c)
end
holder:SetScript("OnUpdate", Update)
