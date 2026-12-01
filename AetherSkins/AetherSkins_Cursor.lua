-- AetherSkins: a soft blue glow under your mouse pointer (user, Dec 1 03:40,
-- mockup mock/cursor_glow_blizz.py option D3 "blue only": under the hand).
-- Addons can't change the pointer itself over the 3D world, so the glow sits
-- under the game's own pointer and follows it. Hidden while you hold a mouse
-- button to turn the camera (the pointer is hidden then too). Switch:
-- AetherSkinsDB.cursorGlow (nil = on), Hub > Window Look, /skins cursor.

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local COLOR = { 0.47, 0.75, 1, 0.78 }      -- a light Aether blue (the mockup's 120,190,255 at 200)
local SIZE = 128                            -- screen pixels across, like the mockup
local OFF_X, OFF_Y = 14, -12                -- from the pointer's tip to the middle of the hand, pixels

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
    glow:SetSize(SIZE / scale, SIZE / scale)
    glow:ClearAllPoints()
    glow:SetPoint("CENTER", UIParent, "BOTTOMLEFT", (x + OFF_X) / scale, (y + OFF_Y) / scale)
    glow:Show()
end)

function AetherSkins_CursorGlow(on)
    if on ~= nil then AetherSkinsDB = AetherSkinsDB or {}; if on then AetherSkinsDB.cursorGlow = nil else AetherSkinsDB.cursorGlow = false end end
    if not On() then glow:Hide() end
    return On()
end
