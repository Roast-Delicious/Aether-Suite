-- AetherSkins: a soft blue glow under your mouse pointer (user, Dec 1 03:40,
-- mockup mock/cursor_glow_blizz.py option D3 "blue only": under the hand).
-- Addons can't change the pointer itself over the 3D world, so the glow sits
-- under the game's own pointer and follows it. Hidden while you hold a mouse
-- button to turn the camera (the pointer is hidden then too). Switch:
-- AetherSkinsDB.cursorGlow (nil = on), Hub > Window Look, /skins cursor.

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
-- Dec 1 04:00 the user picked E (mock/glow_size.py): 48 real pixels at 35%.
-- 1.9.0 measured in the game's 768-tall screen units, so 128 came out about
-- 240 real pixels on a 1440p screen and hid characters.
local COLOR = { 0.47, 0.75, 1, 0.35 }      -- a light Aether blue, faint
local SIZE = 48                             -- real screen pixels across (Hub slider: AetherSkinsDB.cursorSize)
local OFF_X, OFF_Y = 7, -6                  -- from the pointer's tip to the middle of the hand, real pixels

-- Cursor positions are in units where the screen is 768 tall; this turns real pixels into those units.
local function PerPixel()
    local h = GetPhysicalScreenSize and select(2, GetPhysicalScreenSize())
    if not h or h <= 0 then return 1 end
    return 768 / h
end
local function Size() return (AetherSkinsDB and tonumber(AetherSkinsDB.cursorSize)) or SIZE end

local function On() return not AetherSkinsDB or AetherSkinsDB.cursorGlow ~= false end

local glow = CreateFrame("Frame", "AetherSkinsCursorGlow", UIParent)
glow:SetFrameStrata("TOOLTIP")
glow:EnableMouse(false)
local tex = glow:CreateTexture(nil, "BACKGROUND")
tex:SetAllPoints()
tex:SetTexture(MEDIA .. "cursor_glow")
tex:SetBlendMode("ADD")
tex:SetVertexColor(COLOR[1], COLOR[2], COLOR[3], COLOR[4])
glow:Hide()

local driver = CreateFrame("Frame")
driver:SetScript("OnUpdate", function()
    if not On() or (IsMouselooking and IsMouselooking()) then glow:Hide(); return end
    local x, y = GetCursorPosition()
    if not x then glow:Hide(); return end
    local scale = UIParent:GetEffectiveScale()
    local px = PerPixel()
    local size = Size() * px / scale
    glow:SetSize(size, size)
    glow:ClearAllPoints()
    glow:SetPoint("CENTER", UIParent, "BOTTOMLEFT", (x + OFF_X * px) / scale, (y + OFF_Y * px) / scale)
    glow:Show()
end)

function AetherSkins_CursorGlow(on)
    if on ~= nil then AetherSkinsDB = AetherSkinsDB or {}; if on then AetherSkinsDB.cursorGlow = nil else AetherSkinsDB.cursorGlow = false end end
    if not On() then glow:Hide() end
    return On()
end

-- Size in real pixels, 24 to 128 (nil = the default 48).
function AetherSkins_CursorGlowSize(n)
    if n ~= nil then
        AetherSkinsDB = AetherSkinsDB or {}
        n = math.floor(tonumber(n) or SIZE)
        if n < 24 then n = 24 elseif n > 128 then n = 128 end
        AetherSkinsDB.cursorSize = (n ~= SIZE) and n or nil
    end
    return Size()
end
