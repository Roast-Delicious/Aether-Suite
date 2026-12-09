-- AetherSkins: the game's tooltips in the reward card's look (user, Dec 1
-- 04:04, mockup mock/tooltip_style.py option A): navy panel, blue edge with
-- a soft blue glow, and for people and creatures a gold name with a thin
-- gold line under it. Hostile names stay red so you can still tell foes at
-- a glance. Item names keep their quality colors.
-- Safety as in AetherSkins_Windows: Blizzard's own border (NineSlice) is
-- only faded out, never removed; our textures sit under the text.
-- Switch: AetherSkinsDB.tooltipLook (nil = on), Hub > Window Look,
-- /skins tooltip.

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local WHITE = "Interface\\Buttons\\WHITE8X8"
local GOLD = { 1, 0.69, 0 }
local BLUE = { 0.3, 0.65, 1 }
local FILL = { 0.055, 0.1, 0.19, 0.95 }   -- the reward card's navy
local R, GLOW = 6, 5
local FLIP = { TOPLEFT = { 0, 1, 0, 1 }, TOPRIGHT = { 1, 0, 0, 1 }, BOTTOMLEFT = { 0, 1, 1, 0 }, BOTTOMRIGHT = { 1, 0, 1, 0 } }
local CORNERS = { "TOPLEFT", "TOPRIGHT", "BOTTOMLEFT", "BOTTOMRIGHT" }
local TIPS = { "GameTooltip", "ItemRefTooltip", "ShoppingTooltip1", "ShoppingTooltip2" }

local function On() return not AetherSkinsDB or AetherSkinsDB.tooltipLook ~= false end

local skins = setmetatable({}, { __mode = "k" })   -- tooltip -> { textures, divider }

local function Tex(tt, list, layer, sub, file, c)
    local t = tt:CreateTexture(nil, layer, nil, sub)
    t:SetTexture(file)
    t:SetVertexColor(c[1], c[2], c[3], c[4] or 1)
    if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
    list[#list + 1] = t
    return t
end

local function Rounded(tt, list, layer, sub, file, c, line)
    for _, k in ipairs(CORNERS) do
        local t = Tex(tt, list, layer, sub, MEDIA .. file, c)
        local f = FLIP[k]
        t:SetTexCoord(f[1], f[2], f[3], f[4]); t:SetSize(R, R); t:SetPoint(k, tt, k, 0, 0)
    end
    if line then
        local t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("TOPLEFT", R, 0); t:SetPoint("TOPRIGHT", -R, 0); t:SetHeight(1)
        t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("BOTTOMLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", -R, 0); t:SetHeight(1)
        t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("TOPLEFT", 0, -R); t:SetPoint("BOTTOMLEFT", 0, R); t:SetWidth(1)
        t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("TOPRIGHT", 0, -R); t:SetPoint("BOTTOMRIGHT", 0, R); t:SetWidth(1)
    else
        local t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("TOPLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", -R, 0)
        t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("TOPLEFT", 0, -R); t:SetPoint("BOTTOMLEFT", 0, R); t:SetWidth(R)
        t = Tex(tt, list, layer, sub, WHITE, c)
        t:SetPoint("TOPRIGHT", 0, -R); t:SetPoint("BOTTOMRIGHT", 0, R); t:SetWidth(R)
    end
end

local function Build(tt)
    local list = {}
    Rounded(tt, list, "BACKGROUND", -7, "win_round_fill", FILL)
    Rounded(tt, list, "BACKGROUND", -6, "win_round_line", { BLUE[1], BLUE[2], BLUE[3], 0.9 }, true)
    local G = { BLUE[1], BLUE[2], BLUE[3], 0.35 }
    local function Glow(file, l, r, t, b)
        local g = Tex(tt, list, "BACKGROUND", -8, MEDIA .. file, G); g:SetTexCoord(l, r, t, b); return g
    end
    local t = Glow("win_glow_v", 0, 1, 1, 0)
    t:SetPoint("BOTTOMLEFT", tt, "TOPLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", tt, "TOPRIGHT", -R, 0); t:SetHeight(GLOW)
    t = Glow("win_glow_v", 0, 1, 0, 1)
    t:SetPoint("TOPLEFT", tt, "BOTTOMLEFT", R, 0); t:SetPoint("TOPRIGHT", tt, "BOTTOMRIGHT", -R, 0); t:SetHeight(GLOW)
    t = Glow("win_glow_h", 1, 0, 0, 1)
    t:SetPoint("TOPRIGHT", tt, "TOPLEFT", 0, -R); t:SetPoint("BOTTOMRIGHT", tt, "BOTTOMLEFT", 0, R); t:SetWidth(GLOW)
    t = Glow("win_glow_h", 0, 1, 0, 1)
    t:SetPoint("TOPLEFT", tt, "TOPRIGHT", 0, -R); t:SetPoint("BOTTOMLEFT", tt, "BOTTOMRIGHT", 0, R); t:SetWidth(GLOW)
    for _, k in ipairs(CORNERS) do
        local f = FLIP[k]
        t = Glow("win_rglow_c", f[1], f[2], f[3], f[4])
        t:SetSize(GLOW + R, GLOW + R)
        t:SetPoint(k, tt, k, k:find("LEFT") and -GLOW or GLOW, k:find("TOP") and GLOW or -GLOW)
    end
    -- the thin gold line under a unit's name (shown for units only)
    local div = tt:CreateTexture(nil, "OVERLAY")
    div:SetTexture(WHITE); div:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 0.55); div:SetHeight(1); div:Hide()
    skins[tt] = { list = list, div = div }
end

local function Apply(tt)
    if not tt or (tt.IsForbidden and tt:IsForbidden()) then return end
    if On() and not skins[tt] then Build(tt) end
    local s = skins[tt]
    if not s then return end
    local on = On()
    for _, t in ipairs(s.list) do t:SetShown(on) end
    if not on then s.div:Hide() end
    if tt.NineSlice and tt.NineSlice.SetAlpha then tt.NineSlice:SetAlpha(on and 0 or 1) end
end

-- Dec 7 (user 16:08, mock/unit_tooltip_colors.py option A): "Level N" in
-- its difficulty color, the same five as the unit frames' level badge
-- (AetherFrames DIFF): gray (no experience), green, Aether gold (within 2;
-- the suite's only yellow), orange (3-4 above you), red (5+ above, or ??).
-- Players: name and the "Horde"/"Alliance" line in their faction's color.
local DIFF = {
    red = { 1, 0.13, 0.13 }, orange = { 1, 0.5, 0.13 }, gold = { 1, 0.69, 0 },
    green = { 0.25, 0.75, 0.25 }, gray = { 0.55, 0.55, 0.55 },
}
local FACTION = { Alliance = { 0.3, 0.65, 1 }, Horde = { 0.88, 0.28, 0.28 } }
local function Plain(v) return v ~= nil and not (issecretvalue and issecretvalue(v)) end
local function GrayLevel(my)
    if GetQuestGreenRange then
        local ok, r = pcall(GetQuestGreenRange)
        if ok and Plain(r) then return my - r - 1 end
    end
    if my <= 5 then return 0 end                              -- Classic's rule
    if my <= 39 then return my - math.floor(my / 10) - 5 end
    if my <= 59 then return my - math.floor(my / 5) - 1 end
    return my - 12
end
local function LevelColor(lvl)
    if lvl < 0 then return DIFF.red end                       -- ?? (far above you, or a boss)
    local ok, my = pcall(UnitLevel, "player")
    if not ok or not Plain(my) or not my then return DIFF.gold end
    local d = lvl - my
    if d >= 5 then return DIFF.red end
    if d >= 3 then return DIFF.orange end
    if d >= -2 then return DIFF.gold end
    if lvl > GrayLevel(my) then return DIFF.green end
    return DIFF.gray
end
AetherSkins_TooltipLevelColor = LevelColor   -- tests
local function Hex(c) return string.format("ff%02x%02x%02x", math.floor(c[1] * 255 + 0.5), math.floor(c[2] * 255 + 0.5), math.floor(c[3] * 255 + 0.5)) end
local function Escape(t) return (t:gsub("([%^%$%(%)%%%.%[%]%*%+%-%?])", "%%%1")) end

-- Dec 9 (user 14:55-14:57, mock/tooltip_class_color.py): a player's class
-- in the game's class color, the same colors AetherFrames uses behind
-- player portraits.
local function ClassOf(unit)
    local ok, className, token = pcall(UnitClass, unit)
    if not ok or not Plain(className) or not Plain(token) or not className or not token then return nil end
    local c
    if C_ClassColor and C_ClassColor.GetClassColor then
        local okC, col = pcall(C_ClassColor.GetClassColor, token)
        if okC and col and col.r then c = { col.r, col.g, col.b } end
    end
    if not c and RAID_CLASS_COLORS and RAID_CLASS_COLORS[token] then
        local col = RAID_CLASS_COLORS[token]; c = { col.r, col.g, col.b }
    end
    return className, c
end

local function ColorLines(tt, unit, name)
    local okP, isPlayer = pcall(UnitIsPlayer, unit)
    isPlayer = okP and Plain(isPlayer) and isPlayer
    local className, cc
    if isPlayer then className, cc = ClassOf(unit) end
    local fc
    if isPlayer and UnitFactionGroup then
        local okF, faction = pcall(UnitFactionGroup, unit)
        fc = okF and Plain(faction) and FACTION[faction]
        if fc then name:SetTextColor(fc[1], fc[2], fc[3]) end
    end
    local okL, lvl = pcall(UnitLevel, unit)
    local lc = okL and Plain(lvl) and type(lvl) == "number" and LevelColor(lvl)
    local base = tt:GetName() or ""
    local word = Escape(LEVEL or "Level")
    local done = false
    for i = 2, (tt.NumLines and tt:NumLines() or 0) do
        local fs = _G[base .. "TextLeft" .. i]
        local t = fs and fs:GetText()
        if Plain(t) and type(t) == "string" then
            if lc and not done and t:find("^" .. word .. " ") then
                fs:SetText((t:gsub("^(" .. word .. " [^%s]+)", "|c" .. Hex(lc) .. "%1|r", 1)))
                done = true
            elseif isPlayer and (t == (FACTION_HORDE or "Horde") or t == (FACTION_ALLIANCE or "Alliance")) then
                local c = FACTION[t == (FACTION_HORDE or "Horde") and "Horde" or "Alliance"]
                fs:SetTextColor(c[1], c[2], c[3])
            end
        end
    end
    -- the class: its own line ("Mage"), or a word on the race line ("Night
    -- Elf Druid (Player)", "Level 21 Orc Warrior (Player)"); never the guild
    -- line (<...>), and only once
    if not (className and cc) then return end
    local cls = Escape(className)
    for i = 2, (tt.NumLines and tt:NumLines() or 0) do
        local fs = _G[base .. "TextLeft" .. i]
        local t = fs and fs:GetText()
        if Plain(t) and type(t) == "string" and t:sub(1, 1) ~= "<" then
            if t == className then
                fs:SetTextColor(cc[1], cc[2], cc[3])
                return
            end
            local out, n = t:gsub("(%s)(" .. cls .. ")(%s)", "%1|c" .. Hex(cc) .. "%2|r%3", 1)
            if n == 0 then out, n = t:gsub("(%s)(" .. cls .. ")$", "%1|c" .. Hex(cc) .. "%2|r", 1) end
            if n > 0 then
                fs:SetText(out)
                return
            end
        end
    end
end

-- People and creatures: gold name (hostile stays red) and the gold line.
local function OnUnit(tt)
    if not On() or not tt or (tt.IsForbidden and tt:IsForbidden()) then return end
    local s = skins[tt]
    if not s then return end
    local _, unit = tt:GetUnit()
    local name = tt.GetName and _G[(tt:GetName() or "") .. "TextLeft1"]
    if not (unit and name) then return end
    local reaction = UnitReaction and UnitReaction(unit, "player")
    if not (reaction and reaction <= 2) then name:SetTextColor(GOLD[1], GOLD[2], GOLD[3]) end
    pcall(ColorLines, tt, unit, name)
    s.div:ClearAllPoints()
    s.div:SetPoint("TOPLEFT", name, "BOTTOMLEFT", 0, -2)
    s.div:SetPoint("RIGHT", tt, "RIGHT", -10, 0)
    s.div:Show()
end

local function HideDivider(tt)
    local s = skins[tt]
    if s then s.div:Hide() end
end

local function Hook(tt)
    if not tt or not tt.HookScript then return end
    Apply(tt)
    tt:HookScript("OnShow", Apply)
    tt:HookScript("OnHide", HideDivider)
    pcall(tt.HookScript, tt, "OnTooltipCleared", HideDivider)
    if not (TooltipDataProcessor and Enum and Enum.TooltipDataType) then
        pcall(tt.HookScript, tt, "OnTooltipSetUnit", OnUnit)
    end
end

for _, name in ipairs(TIPS) do pcall(Hook, _G[name]) end
if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType and Enum.TooltipDataType.Unit then
    TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Unit, function(tt) if skins[tt] then pcall(OnUnit, tt) end end)
end

function AetherSkins_TooltipLook(on)
    if on ~= nil then
        AetherSkinsDB = AetherSkinsDB or {}
        if on then AetherSkinsDB.tooltipLook = nil else AetherSkinsDB.tooltipLook = false end
        for _, name in ipairs(TIPS) do pcall(Apply, _G[name]) end
    end
    return On()
end
