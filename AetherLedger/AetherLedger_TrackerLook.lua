-- ==========================================
-- AetherLedger: the quest tracker's Aether look
-- Restyles Blizzard's objectives list (the quest tracker on your screen):
--  * the "All Objectives" bar is hidden (each section keeps its own fold);
--  * section headers ("Quests"): a navy band that fades out to the right,
--    Aether-gold text, a gold line that tapers at both ends, and a plain
--    gold - / + instead of Blizzard's button;
--  * quest icons: a navy disc with a gold ring and gold dots (in progress)
--    or a gold "?" (ready to turn in);
--  * yellow text becomes the Aether gold; "Ready for turn-in" turns sky blue;
--  * the Aether font (Fira Sans), and a soft blue band behind a quest you
--    point at.
-- Only looks are changed: Blizzard's tracker still lays everything out and
-- handles every click. Nothing runs on its own; it reapplies right after
-- the tracker updates. Turn it off in AetherHub (AetherLedger tab).
-- ==========================================

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local WHITE = "Interface\\Buttons\\WHITE8X8"
local GOLD  = { 1, 0.69, 0 }
local NAVY  = { 0.075, 0.157, 0.29 }
local BLUE  = { 0.3, 0.65, 1 }
local READY = BLUE                           -- Aether Blue #4DA6FF: "Ready for turn-in"

local function Wants()
    return not (AetherHub_Profile and AetherHub_Profile.Interest) or AetherHub_Profile.Interest("trackerLook")
end

local function FontFile(weight)
    return (AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-") .. weight .. ".ttf"
end

-- ------------------------------------------
-- Colors: yellow becomes the Aether gold
-- ------------------------------------------
-- Any yellow (red full, green 0.75-0.92, blue low) is swapped for the gold at
-- the same brightness; other colors are left alone. "Ready for turn-in" is
-- sky blue. Runs after Blizzard sets a color, so it never fights the game.
local function IsYellow(r, g, b)
    return r and r > 0.6 and g > r * 0.72 and g < r * 0.93 and b < 0.3 * r
end

-- Yellow color codes inside the text ("|cffffd100[35] Tiger Mastery|r") too.
local function GoldCodes(text)
    return (text:gsub("|c(%x%x)(%x%x)(%x%x)(%x%x)", function(a, r, g, b)
        local R, G, B = tonumber(r, 16) / 255, tonumber(g, 16) / 255, tonumber(b, 16) / 255
        if IsYellow(R, G, B) then
            return string.format("|c%s%02x%02x%02x", a, math.floor(R * 255 + 0.5), math.floor(R * GOLD[2] * 255 + 0.5), 0)
        end
    end))
end

-- Quest names: the map log's colors (user, Nov 25 14:32): a lighter red and
-- orange that read on the busy world, and a dark shadow under them.
local nameHooked, nameBusy = setmetatable({}, { __mode = "k" }), setmetatable({}, { __mode = "k" })
-- Forever writes the level and its difficulty color INTO the title
-- ("|cffff1a1a[60] Craftsman's Writ|r"), so the color setter never sees
-- the red (user 16:53, screenshot red = 255,26,26): codes get the same
-- swap as the text color.
local function NameCodes(text)
    return (text:gsub("|c(%x%x)(%x%x)(%x%x)(%x%x)", function(a, r, g, b)
        local R, G, B = tonumber(r, 16) / 255, tonumber(g, 16) / 255, tonumber(b, 16) / 255
        if R > 0.9 and G < 0.2 and B < 0.3 then return "|c" .. a .. "ff6058" end
        if R > 0.9 and G > 0.4 and G < 0.6 and B < 0.4 then return "|c" .. a .. "ff9654" end
    end))
end
AetherLedger_TrackerNameCodes = NameCodes   -- for tests
local function NameColor(fs)
    if not fs or not fs.GetTextColor then return end
    if fs.SetShadowColor then fs:SetShadowColor(0, 0, 0, 0.9); fs:SetShadowOffset(1, -1) end
    local r, g, b = fs:GetTextColor()
    if type(r) ~= "number" or (issecretvalue and issecretvalue(r)) then return end
    nameBusy[fs] = true
    if r > 0.9 and g < 0.2 then fs:SetTextColor(1, 0.376, 0.345)
    elseif r > 0.9 and g > 0.4 and g < 0.6 and b < 0.4 then fs:SetTextColor(1, 0.588, 0.329) end
    local text = fs.GetText and fs:GetText()
    if type(text) == "string" and not (issecretvalue and issecretvalue(text)) and text:find("|c", 1, true) then
        local soft = NameCodes(text)
        if soft ~= text then fs:SetText(soft) end
    end
    nameBusy[fs] = nil
    -- Blizzard sets the title's color again on every tracker update and on
    -- hover; ours goes back on right after (user 16:33: red unchanged)
    if hooksecurefunc and not nameHooked[fs] then
        nameHooked[fs] = true
        for _, m in ipairs({ "SetTextColor", "SetText", "SetFormattedText" }) do
            if fs[m] then hooksecurefunc(fs, m, function(self)
                if not nameBusy[self] and Wants() then NameColor(self) end
            end) end
        end
    end
end
AetherLedger_TrackerNameColor = NameColor   -- for tests

local function Recolor(fs, ready)
    if not fs or not fs.GetTextColor then return end
    if ready then fs:SetTextColor(READY[1], READY[2], READY[3]); return end
    local r, g, b = fs:GetTextColor()
    if IsYellow(r, g, b) then fs:SetTextColor(r * GOLD[1], r * GOLD[2], r * GOLD[3]) end
    local text = fs.GetText and fs:GetText()
    if type(text) == "string" and text:find("|c", 1, true) then
        local gold = GoldCodes(text)
        if gold ~= text then fs:SetText(gold) end
    end
end

-- ------------------------------------------
-- Fonts
-- ------------------------------------------
-- The tracker's two font objects (lines and headers) get Fira Sans at the size
-- the game picked (it changes with the tracker's text-size setting).
local function ApplyFonts()
    for name, weight in pairs({ ObjectiveTrackerLineFont = "Regular", ObjectiveTrackerHeaderFont = "SemiBold" }) do
        local f = _G[name]
        if f and f.GetFont then
            local file, size, flags = f:GetFont()
            if file and size and not tostring(file):find("FiraSans") then
                pcall(f.SetFont, f, FontFile(weight), size, flags or "")
            end
        end
    end
end

-- ------------------------------------------
-- Section headers ("Quests", "Campaign", ...)
-- ------------------------------------------
local function StyleHeader(header)
    if not header or header.aether then return end
    header.aether = true
    -- Blizzard's brown bar and its glow go; the sweep of light on a new quest stays.
    if header.Background then header.Background:SetTexture(nil) end
    if header.Glow then header.Glow:SetTexture(nil) end

    local band = header:CreateTexture(nil, "BACKGROUND", nil, -1)
    band:SetTexture(MEDIA .. "trk_band")
    band:SetVertexColor(NAVY[1], NAVY[2], NAVY[3], 0.9)
    band:SetPoint("TOPLEFT", -4, -1)
    band:SetPoint("BOTTOMRIGHT", 10, 2)

    local line = header:CreateTexture(nil, "BACKGROUND", nil, 1)
    line:SetTexture(MEDIA .. "trk_line")
    line:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1)
    line:SetPoint("BOTTOMLEFT", -6, -1)
    line:SetPoint("BOTTOMRIGHT", 6, -1)
    line:SetHeight(4)

    if header.Text then header.Text:SetTextColor(GOLD[1], GOLD[2], GOLD[3]) end

    -- A plain gold - (open) or + (folded) in place of Blizzard's button art.
    local mb = header.MinimizeButton
    if mb then
        for _, get in ipairs({ "GetNormalTexture", "GetPushedTexture", "GetHighlightTexture" }) do
            local t = mb[get] and mb[get](mb)
            if t then t:SetAlpha(0) end
        end
        local glyph = mb:CreateFontString(nil, "OVERLAY")
        if not pcall(glyph.SetFont, glyph, FontFile("Bold"), 16, "") then glyph:SetFontObject("GameFontNormalLarge") end
        glyph:SetPoint("CENTER", 0, 1)
        glyph:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
        glyph:SetShadowColor(0, 0, 0, 1); glyph:SetShadowOffset(1, -1)
        header.aetherGlyph = glyph
        local function Sync(_, collapsed) glyph:SetText(collapsed and "+" or "–") end
        Sync(nil, header.GetParent and header:GetParent() and header:GetParent().IsCollapsed
            and header:GetParent():IsCollapsed())
        if header.SetCollapsed then hooksecurefunc(header, "SetCollapsed", Sync) end
        mb:HookScript("OnEnter", function() glyph:SetTextColor(1, 1, 1) end)   -- white on hover (Aether gold is the only yellow)
        mb:HookScript("OnLeave", function() glyph:SetTextColor(GOLD[1], GOLD[2], GOLD[3]) end)
    end
end

-- ------------------------------------------
-- Quest icons
-- ------------------------------------------
-- An overlay on Blizzard's button: it covers the old art, takes no clicks
-- (the button underneath still handles them), and follows the quest's state.
-- It's a child of the BLOCK, only anchored to the button: Blizzard's "pop"
-- animation when a quest is added or handed in scales the button itself, and
-- as the button's child our disc was scaled with it until it filled the
-- screen (user's video, Nov 25). Anchors follow the button's real size and
-- place, not the animation, so the Aether icon just stays put.
-- ------------------------------------------
-- Quest zoom (user's pick b, Nov 25): a quest you accept flies onto the list
-- (the icon starts about a third of the screen across, faint, and shrinks
-- into its spot as it turns solid); a quest you hand in swells and fades
-- off. 0.6 s each. Ours, on our own icon: Blizzard's pop scaled the real
-- button so far on Forever that it covered the screen.
-- ------------------------------------------
local ZOOM, ZOOM_TIME = 25, 0.6
local justAccepted = {}                  -- questID -> time accepted
local byQuest = {}                       -- questID -> overlay on screen now

local function ScaleAnim(ag, from, to, smoothing)
    local a = ag:CreateAnimation("Scale")
    if not a then return end
    a:SetDuration(ZOOM_TIME)
    if a.SetScaleFrom then a:SetScaleFrom(from, from); a:SetScaleTo(to, to)
    elseif a.SetFromScale then a:SetFromScale(from, from); a:SetToScale(to, to) end
    if a.SetOrigin then a:SetOrigin("CENTER", 0, 0) end
    if smoothing and a.SetSmoothing then a:SetSmoothing(smoothing) end
    return a
end
local function AlphaAnim(ag, from, to, dur, smoothing)
    local a = ag:CreateAnimation("Alpha")
    if not a then return end
    a:SetDuration(dur)
    if a.SetFromAlpha then a:SetFromAlpha(from); a:SetToAlpha(to) end
    if smoothing and a.SetSmoothing then a:SetSmoothing(smoothing) end
    return a
end

local function ZoomIn(o)
    if not o.CreateAnimationGroup then return end
    if not o.zoomIn then
        local ag = o:CreateAnimationGroup()
        if not ag then return end
        ScaleAnim(ag, ZOOM, 1, "OUT")
        AlphaAnim(ag, 0, 1, ZOOM_TIME * 0.35, nil)
        o.zoomIn = ag
    end
    o.zoomIn:Stop()
    o.zoomIn:Play()
    o.zoomedAt = GetTime and GetTime() or 0
end

-- The handed-in quest's row goes at once, so a copy of its icon plays the
-- swell above everything, then hides.
local ghost
local function ZoomOut(o)
    if not (o and o.GetCenter and UIParent) then return end
    local x, y = o:GetCenter()
    local w = o:GetWidth()
    if not (x and y and w and w > 0) then return end
    local k = (o:GetEffectiveScale() or 1) / (UIParent:GetEffectiveScale() or 1)
    if not ghost then
        ghost = CreateFrame("Frame", nil, UIParent)
        ghost:SetFrameStrata("HIGH")
        ghost:EnableMouse(false)
        local function Tex(file, layer, sub, c, a)
            local t = ghost:CreateTexture(nil, layer, nil, sub)
            t:SetAllPoints(); t:SetTexture(MEDIA .. file); t:SetVertexColor(c[1], c[2], c[3], a or 1)
            return t
        end
        Tex("trk_disc", "ARTWORK", 0, NAVY, 0.96)
        Tex("trk_ring", "ARTWORK", 1, GOLD)
        ghost.mark = ghost:CreateFontString(nil, "OVERLAY")
        if not pcall(ghost.mark.SetFont, ghost.mark, FontFile("Bold"), 13, "") then ghost.mark:SetFontObject("GameFontNormal") end
        ghost.mark:SetPoint("CENTER", 0.5, 0); ghost.mark:SetText("?"); ghost.mark:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
        local ag = ghost.CreateAnimationGroup and ghost:CreateAnimationGroup()
        if ag then
            ScaleAnim(ag, 1, ZOOM, "IN")
            AlphaAnim(ag, 1, 0, ZOOM_TIME, "IN")
            ag:SetScript("OnFinished", function() ghost:Hide() end)
            ghost.anim = ag
        end
    end
    ghost:ClearAllPoints()
    ghost:SetSize(w * k, w * k)
    ghost:SetPoint("CENTER", UIParent, "BOTTOMLEFT", x * k, y * k)
    ghost:Show()
    if ghost.anim then ghost.anim:Stop(); ghost.anim:Play() else ghost:Hide() end
end

local zev = CreateFrame("Frame")
zev:RegisterEvent("QUEST_ACCEPTED")
zev:RegisterEvent("QUEST_TURNED_IN")
zev:SetScript("OnEvent", function(_, event, a1, a2)
    if not Wants() then return end
    -- QUEST_ACCEPTED is (questID) on newer clients, (logIndex, questID) on older ones
    local id = (event == "QUEST_ACCEPTED" and a2) or a1
    if event == "QUEST_ACCEPTED" then
        id = tonumber(a2) or tonumber(a1)
        if id then justAccepted[id] = GetTime and GetTime() or 0 end
    elseif tonumber(id) then
        pcall(ZoomOut, byQuest[tonumber(id)])
    end
end)

AetherLedger_TrackerZoom = { ZoomIn = ZoomIn, ZoomOut = ZoomOut, accepted = justAccepted, byQuest = byQuest }

local overlays = setmetatable({}, { __mode = "k" })   -- button -> overlay
function AetherLedger_TrackerIconFor(button) return overlays[button] end   -- for tests and /ledger debug
-- Dec 8 (user: new players won't guess the icons): pointing at a quest's
-- icon says what it shows and what a click does. Off: AetherHubDB.markTips.
local ICON_MEANS = {
    open = "|cffffb000Dots:|r in progress",
    ready = "|cffffb000?:|r ready to turn in",
    away = "|cffffb000Check:|r ready, turned in in another zone",
}
function AetherLedger_TrackerIconLines(o)
    if not o or (AetherHubDB and AetherHubDB.markTips == false) then return nil end
    local lines = { ICON_MEANS[o.state or "open"] }
    if o.className then lines[#lines + 1] = "Class-colored inset: " .. o.className .. " quest" end
    if o.followed then lines[#lines + 1] = "|cffffb000Gold glow:|r your selected quest: it stays here in every zone" end
    if not (AetherLedgerDB and AetherLedgerDB.turnInDirections == false) then
        lines[#lines + 1] = (o.state == "open") and "Click: directions to the quest's area" or "Click: directions to the turn-in"
    end
    return lines
end
local WARLOCK_INSET = { r = 0.66, g = 0.40, b = 0.90 }
local function QuestClassColor(qid)
    local tracker = AetherLedger_Tracker
    if not (qid and UnitClass and tracker and tracker.IsClassQuest and tracker.IsClassQuest(qid)) then return end
    local name, token = UnitClass("player")
    if not token then return end
    -- The stock periwinkle reads as blue at quest-icon size.
    if token == "WARLOCK" then return WARLOCK_INSET, name end
    local color = C_ClassColor and C_ClassColor.GetClassColor and C_ClassColor.GetClassColor(token)
    color = color or (RAID_CLASS_COLORS and RAID_CLASS_COLORS[token])
    if color then return color, name end
end

local function CreateClassInset(icon, parent, layer, sublevel)
    local function Layer(file, sublevel)
        local texture = parent:CreateTexture(nil, layer, nil, sublevel)
        texture:SetTexture(MEDIA .. file)
        texture:SetPoint("TOPLEFT", parent, "TOPLEFT", 3, -3)
        texture:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -3, 3)
        return texture
    end
    icon.classFill = Layer("trk_disc", sublevel)
    icon.classRing = Layer("trk_ring", sublevel + 1)
end

local function PaintClassInset(icon, color)
    icon.classFill:SetShown(color ~= nil)
    icon.classRing:SetShown(color ~= nil)
    if color then
        icon.classFill:SetVertexColor(color.r, color.g, color.b, 1)
        icon.classRing:SetVertexColor(color.r, color.g, color.b, 1)
    end
end

local journalInsets = setmetatable({}, { __mode = "k" })
-- "solo" after the title of a dungeon quest you can do alone now (Ledger
-- 1.26.0, user Dec 13, design C): a small Aether-blue tag; pointing at it
-- says why (tooltips explain every mark, user Dec 8).
local function SoloTip(self)
    local T = AetherLedger_Tracker
    local name = self.dungeon
    if not (T and name) then return end
    local _, low, top = T.DungeonLevels(name)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine("Solo", BLUE[1], BLUE[2], BLUE[3])
    GameTooltip:AddLine(string.format("You're %d or more levels above %s's top level (%d), so you can likely do it alone.",
        T.SoloMargin(), name, top or 0), 1, 1, 1, true)
    if low and top then GameTooltip:AddLine(string.format("%s: levels %d-%d", name, low, top), 0.67, 0.71, 0.78) end
    GameTooltip:AddLine("Change the margin: Hub > Quests & Mobs.", 0.6, 0.64, 0.71, true)
    GameTooltip:Show()
end
-- holder = the tracker block or journal button; head = its title text.
local function SoloTagOn(holder, head, questID)
    local T = AetherLedger_Tracker
    local dungeon = Wants() and T and T.SoloOf and T.SoloOf(tonumber(questID))
    local tag = rawget(holder, "aetherSolo")
    if not dungeon then if tag then tag:Hide() end; return end
    if not tag then
        tag = CreateFrame("Frame", nil, holder, "BackdropTemplate")
        tag:SetSize(30, 14)
        if tag.SetBackdrop then
            tag:SetBackdrop({ bgFile = WHITE, edgeFile = WHITE, edgeSize = 1 })
            tag:SetBackdropColor(0.047, 0.11, 0.2, 0.92)
            tag:SetBackdropBorderColor(BLUE[1], BLUE[2], BLUE[3], 1)
        end
        tag.text = tag:CreateFontString(nil, "OVERLAY")
        if not pcall(tag.text.SetFont, tag.text, FontFile("SemiBold"), 10, "") then tag.text:SetFontObject("GameFontNormalSmall") end
        tag.text:SetPoint("CENTER", 0, 0)
        tag.text:SetText("solo")
        tag.text:SetTextColor(BLUE[1], BLUE[2], BLUE[3])
        tag:SetWidth(math.max(26, (tag.text:GetStringWidth() or 20) + 10))
        tag:EnableMouse(true)
        tag:SetScript("OnEnter", SoloTip)
        tag:SetScript("OnLeave", function() GameTooltip:Hide() end)
        holder.aetherSolo = tag
    end
    tag.dungeon = dungeon
    tag:ClearAllPoints()
    if head then
        local w = (head.GetUnboundedStringWidth and head:GetUnboundedStringWidth()) or head:GetStringWidth() or 0
        local room = (head.GetWidth and head:GetWidth()) or w
        tag:SetPoint("LEFT", head, "LEFT", math.min(w, room > 0 and room or w) + 6, 0)
    else
        tag:SetPoint("TOPRIGHT", holder, "TOPRIGHT", 0, 0)
    end
    tag:SetFrameLevel((holder.GetFrameLevel and holder:GetFrameLevel() or 1) + 5)
    tag:Show()
end
local function SoloTag(block) SoloTagOn(block, block.HeaderText, block.id) end
AetherLedger_TrackerSoloTag = SoloTag   -- for tests
AetherLedger_SoloTagOn = SoloTagOn

local function PaintJournal()
    local map = _G.QuestMapFrame
    local quests = map and map.QuestsFrame
    local scroll = quests and quests.ScrollFrame
    local contents = scroll and scroll.Contents
    local pool = contents and contents.buttonPool
    if not (pool and pool.EnumerateActive) then return end
    local enabled = Wants()
    for button in pool:EnumerateActive() do
        local color = enabled and QuestClassColor(button:GetQuestID()) or nil
        local inset = journalInsets[button]
        if color and not inset then
            inset = {}
            -- Above AetherSkins' ARTWORK disc, below its OVERLAY glyphs
            -- and Blizzard's child Display frame.
            CreateClassInset(inset, button, "OVERLAY", -2)
            journalInsets[button] = inset
        end
        if inset then PaintClassInset(inset, color) end
        -- the "solo" tag after a soloable dungeon quest's title (user, Dec 13 07:33:
        -- "should be visible in the quest journal as well")
        SoloTagOn(button, button.Text or button.Title, button:GetQuestID())
    end
end

-- The world map's quest pins too (user, Dec 14 13:48: "the class quest
-- should show class colors on both the tracker and the world map"; picked
-- A 13:55, mock class_quest_color_mockup.png): the pin's navy fill turns
-- the class color, inside its gold ring and under its gold dots. Not on the
-- quest you're following: its pin is gold (the picked look), so it shows.
local mapPins = setmetatable({}, { __mode = "k" })
local PIN_FILL = 14          -- AetherSkins' pin: an 18 px disc and ring
local function PinQuestID(pin)
    local id = pin.questID
    if not id and pin.GetQuestID then
        local ok, v = pcall(pin.GetQuestID, pin)
        if ok then id = v end
    end
    if type(id) ~= "number" or (issecretvalue and issecretvalue(id)) then return nil end
    return id
end
local function PaintMapPins()
    local map = _G.WorldMapFrame
    local canvas = map and map.GetCanvas and map:GetCanvas()
    if not (canvas and canvas.GetChildren) then return end
    local enabled = Wants()
    local followed = C_SuperTrack and C_SuperTrack.GetSuperTrackedQuestID and C_SuperTrack.GetSuperTrackedQuestID()
    -- quest pins as Pathfinder finds them (template name not pinned down in
    -- Forever): a template with "Quest" in it (not the area blobs) and a quest
    for _, pin in ipairs({ canvas:GetChildren() }) do
        local t = pin.pinTemplate
        local qid = type(t) == "string" and t:find("Quest", 1, true) and not t:find("Blob", 1, true) and PinQuestID(pin)
        local color = enabled and qid and qid ~= followed and QuestClassColor(qid) or nil
        local fill = mapPins[pin]
        if color and not fill and pin.CreateTexture then
            -- above AetherSkins' disc and ring (ARTWORK 6, 7), below its dots
            fill = pin:CreateTexture(nil, "OVERLAY", nil, -2)
            fill:SetTexture(MEDIA .. "trk_disc")
            fill:SetSize(PIN_FILL, PIN_FILL)
            fill:SetPoint("CENTER", pin, "CENTER")
            mapPins[pin] = fill
        end
        if fill then
            fill:SetShown(color ~= nil)
            if color then fill:SetVertexColor(color.r, color.g, color.b, 1) end
        end
    end
end
AetherLedger_TrackerPaintMapPins = PaintMapPins   -- for tests
local mapWatch
local function InstallMapPins()
    local map = _G.WorldMapFrame
    if mapWatch or not (map and CreateFrame) then return end
    -- pins come and go with the map: paint twice a second while it's open
    mapWatch = CreateFrame("Frame", nil, map)
    local t = 0
    mapWatch:SetScript("OnUpdate", function(_, dt)
        t = t + (dt or 0)
        if t < 0.5 then return end
        t = 0
        pcall(PaintMapPins)
    end)
end

local journalHooked = false
local function InstallJournal()
    pcall(InstallMapPins)
    if not journalHooked and type(_G.QuestLogQuests_Update) == "function" then
        hooksecurefunc("QuestLogQuests_Update", PaintJournal)
        journalHooked = true
    end
    if journalHooked then PaintJournal() end
end

local function StyleIcon(block)
    local button = block.poiButton
    if not button then return end
    local o = overlays[button]
    if o and o:GetParent() ~= block then o:Hide(); o = nil end   -- pooled button moved to another block
    -- a finished quest's icon: click for directions to its turn-in (the
    -- game's own click still runs first)
    if not button.aetherTurnIn and button.HookScript then
        button.aetherTurnIn = true
        button:HookScript("OnEnter", function(self)
            local lines = AetherLedger_TrackerIconLines(overlays[self])
            if not (lines and GameTooltip) then return end
            if not GameTooltip:IsOwned(self) then GameTooltip:SetOwner(self, "ANCHOR_LEFT") end
            for _, l in ipairs(lines) do GameTooltip:AddLine(l, 0.85, 0.87, 0.9, true) end
            GameTooltip:Show()
        end)
        button:HookScript("OnLeave", function(self) if GameTooltip and GameTooltip:IsOwned(self) then GameTooltip:Hide() end end)
        button:HookScript("OnClick", function(self)
            local qid = self.questID or (self.GetQuestID and self:GetQuestID())
            -- ready: to its turn-in; unfinished: to its area (Nov 27). The
            -- world map's picks go the same way (AetherLedger_FollowQuest).
            if qid and AetherLedger_FollowQuest then
                local ok, err = pcall(AetherLedger_FollowQuest, qid)
                if not ok and AetherHub_RecordError then pcall(AetherHub_RecordError, "Caught error", "AetherLedger, directions from the tracker: " .. tostring(err)) end
            end
        end)
    end
    if not o then
        o = CreateFrame("Frame", nil, block)
        o:SetPoint("TOPLEFT", button, "TOPLEFT", -1, 1)
        o:SetPoint("BOTTOMRIGHT", button, "BOTTOMRIGHT", 1, -1)
        o:SetFrameLevel(button:GetFrameLevel() + 5)
        o:EnableMouse(false)
        local function Tex(file, layer, sub, c, a)
            local t = o:CreateTexture(nil, layer, nil, sub)
            t:SetAllPoints()
            t:SetTexture(MEDIA .. file)
            t:SetVertexColor(c[1], c[2], c[3], a or 1)
            return t
        end
        o.glow = o:CreateTexture(nil, "BACKGROUND")
        o.glow:SetTexture(MEDIA .. "trk_disc")
        o.glow:SetPoint("TOPLEFT", -5, 5); o.glow:SetPoint("BOTTOMRIGHT", 5, -5)
        o.glow:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 0.35)
        o.glow:SetBlendMode("ADD")
        o.disc = Tex("trk_disc", "ARTWORK", 0, NAVY, 0.96)
        o.ring = Tex("trk_ring", "ARTWORK", 1, GOLD)
        CreateClassInset(o, o, "ARTWORK", 2)
        o.dots = Tex("trk_dots", "OVERLAY", 0, GOLD)
        o.mark = o:CreateFontString(nil, "OVERLAY")
        if not pcall(o.mark.SetFont, o.mark, FontFile("Bold"), 13, "") then o.mark:SetFontObject("GameFontNormal") end
        o.mark:SetPoint("CENTER", 0.5, 0)
        o.mark:SetText("?")
        o.mark:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
        -- finished and handed in elsewhere: a gold check in place of the
        -- "?" (approved Nov 25, mock/trk_check.py A)
        o.check = Tex("trk_check", "OVERLAY", 1, GOLD)
        o.check:ClearAllPoints(); o.check:SetPoint("TOPLEFT", 4, -4); o.check:SetPoint("BOTTOMRIGHT", -4, 4)
        overlays[button] = o
        -- hide with the button (it's no longer our parent)
        if button.HookScript then button:HookScript("OnHide", function(b) local x = overlays[b]; if x then x:Hide() end end) end
    end
    o:SetFrameLevel(button:GetFrameLevel() + 5)
    -- Blizzard's own icon art turns invisible: our icon is the one you see,
    -- and their pop animation then has nothing to balloon.
    if not o.fadedArt and button.GetRegions then
        for _, r in ipairs({ button:GetRegions() }) do if type(r) == "table" and r.SetAlpha then r:SetAlpha(0) end end
        if button.GetChildren then
            for _, c in ipairs({ button:GetChildren() }) do if type(c) == "table" and c.SetAlpha then c:SetAlpha(0) end end
        end
        o.fadedArt = true
    end
    local qid = tonumber(block.id)
    local classColor, className = QuestClassColor(qid)
    o.className = className
    PaintClassInset(o, classColor)
    if qid then
        byQuest[qid] = o
        local t = justAccepted[qid]
        if t and (GetTime and GetTime() or 0) - t < 6 then
            justAccepted[qid] = nil
            pcall(ZoomIn, o)
        end
    end
    local done = block.poiIsComplete and true or false
    local away = done and qid and AetherLedger_Tracker and AetherLedger_Tracker.ElsewhereZone
                 and AetherLedger_Tracker.ElsewhereZone(qid) and true or false
    o.ring:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1)   -- gold like the others (user, Nov 25 10:55)
    o.dots:SetShown(not done)
    o.mark:SetShown(done and not away)
    o.check:SetShown(away)
    -- your selected quest (the game's own pick when you've none: a waypoint
    -- or a reload takes the game's away)
    local sel = AetherLedger_Tracker and AetherLedger_Tracker.Selected and AetherLedger_Tracker.Selected()
    local followed
    if sel then followed = sel == qid else followed = block.poiIsSuperTracked and true or false end
    o.glow:SetShown(followed)
    o.state = away and "away" or (done and "ready" or "open")
    o.followed = followed
    o:Show()
end

-- ------------------------------------------
-- Quest blocks
-- ------------------------------------------
local function ReadyLine(line)
    local t = line and line.Text and line.Text:GetText()
    if not t or not QUEST_WATCH_QUEST_READY or (issecretvalue and issecretvalue(t)) then return false end
    return t:sub(1, #QUEST_WATCH_QUEST_READY) == QUEST_WATCH_QUEST_READY
end


local function Paint(block)
    if not block then return end
    SoloTag(block)
    Recolor(block.HeaderText)
    NameColor(block.HeaderText)
    -- A finished quest handed in elsewhere (kept at the bottom by the tracker):
    -- "Ready for turn-in: Orgrimmar".
    local where = AetherLedger_Tracker and AetherLedger_Tracker.ElsewhereZone and AetherLedger_Tracker.ElsewhereZone(tonumber(block.id))
    for _, line in pairs(block.usedLines or {}) do
        if where and ReadyLine(line) and line.Text:GetText() == QUEST_WATCH_QUEST_READY then
            line.Text:SetText(QUEST_WATCH_QUEST_READY .. ": " .. where)
        end
        Recolor(line.Text, ReadyLine(line))
        if line.Dash then Recolor(line.Dash) end
    end
    if block.poiButton then StyleIcon(block) end
end

-- A soft blue band behind the quest you point at.
local function HookBlock(block)
    if block.aetherHooked then return end
    block.aetherHooked = true
    local band = block:CreateTexture(nil, "BACKGROUND", nil, -2)
    band:SetTexture(MEDIA .. "trk_band")
    band:SetVertexColor(BLUE[1], BLUE[2], BLUE[3], 0.22)
    band:SetPoint("TOPLEFT", -30, 3)
    band:SetPoint("BOTTOMRIGHT", 10, -3)
    band:Hide()
    block.aetherHover = band
    if block.UpdateHighlight then
        hooksecurefunc(block, "UpdateHighlight", function(self)
            if self.aetherHover then self.aetherHover:SetShown(self.isHighlighted and true or false) end
            Paint(self)
        end)
    end
end

-- A tapered gold line above the first finished quest that's handed in
-- elsewhere: the divider between "your zone" and "hand in elsewhere" (user,
-- Nov 25). One per module, on the block it marks; hidden when there are none.
local dividers = setmetatable({}, { __mode = "k" })   -- module -> texture
local function Divider(module, block)
    local d = dividers[module]
    if not block then if d then d:Hide() end; return end
    if not d or d:GetParent() ~= block then
        if d then d:Hide() end
        d = block:CreateTexture(nil, "OVERLAY")
        d:SetTexture(MEDIA .. "trk_line")
        d:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 0.85)
        d:SetHeight(4)
        dividers[module] = d
    end
    d:ClearAllPoints()
    -- Sits in the gap above the block, clear of its title (user, Nov 25:
    -- the title touched the line). Blizzard places the blocks, so the line
    -- moves up instead of the block moving down.
    d:SetPoint("BOTTOMLEFT", block, "TOPLEFT", -6, 5)
    d:SetPoint("BOTTOMRIGHT", block, "TOPRIGHT", 6, 5)
    d:Show()
end


-- ------------------------------------------
-- Elite and dungeon counter (user, Dec 12, design A)
-- ------------------------------------------
-- Under the last quest: "Elite 3 2   Dungeon 1", one number per difficulty
-- color (gray, green, gold, orange, red: easiest first). Hover lists them;
-- click shows them on the tracker for now (click again to take them off).
local TIER_ORDER = { "gray", "green", "gold", "orange", "red" }
local TIER_HEX = { gray = "9d9d9d", green = "40bf40", gold = "ffb000", orange = "ff9654", red = "ff6058" }
local LABEL_HEX = "aab4c8"
local counter
local function TierNumbers(counts)
    local nums = {}
    for _, tier in ipairs(TIER_ORDER) do
        if counts[tier] then nums[#nums + 1] = "|cff" .. TIER_HEX[tier] .. counts[tier] .. "|r" end
    end
    return table.concat(nums, " ")
end
local function CounterText(hidden, shown)
    local T = AetherLedger_Tracker
    local parts = {}
    for _, kind in ipairs({ "elite", "dungeon" }) do
        local list = hidden[kind] or {}
        if #list > 0 then
            local n = {}
            for _, q in ipairs(list) do
                local t = T.Tier(q.level or 0)
                n[t] = (n[t] or 0) + 1
            end
            parts[#parts + 1] = "|cff" .. LABEL_HEX .. (kind == "elite" and "Elite" or "Dungeon") .. "|r  "
                .. TierNumbers(n)
        end
    end
    if #parts == 0 then return nil end
    return table.concat(parts, "      ") .. (shown and ("   |cff" .. LABEL_HEX .. "(shown)|r") or "")
end
local function ZoneTotalText(stats)
    if stats.total == 0 then return nil end
    return "|cff" .. LABEL_HEX .. "All|r  " .. TierNumbers(stats.tiers)
end
local function AddGroupTip(hidden, shown)
    local T = AetherLedger_Tracker
    GameTooltip:AddLine("Elite and dungeon quests", GOLD[1], GOLD[2], GOLD[3])
    GameTooltip:AddLine(shown and "Shown on the tracker for now. The numbers count them by difficulty color."
        or "Kept off the tracker, since they're for a group. The numbers count them by difficulty color.", 1, 1, 1, true)
    for _, kind in ipairs({ "elite", "dungeon" }) do
        local list = hidden[kind] or {}
        if #list > 0 then
            GameTooltip:AddLine(kind == "elite" and "Elite" or "Dungeon", 0.67, 0.71, 0.78)
            table.sort(list, function(a, b)
                if (a.level or 0) ~= (b.level or 0) then return (a.level or 0) < (b.level or 0) end
                return tostring(a.title) < tostring(b.title)
            end)
            for _, q in ipairs(list) do
                local title = tostring(q.title):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
                if not title:find("^%[") then title = "[" .. tostring(q.level or "?") .. "] " .. title end
                local hex = TIER_HEX[T.Tier(q.level or 0)]
                GameTooltip:AddLine("  " .. title, tonumber(hex:sub(1, 2), 16) / 255,
                    tonumber(hex:sub(3, 4), 16) / 255, tonumber(hex:sub(5, 6), 16) / 255)
            end
        end
    end
    GameTooltip:AddLine(shown and "Click: take them off the tracker" or "Click: show them on the tracker (red ones stay off)",
        BLUE[1], BLUE[2], BLUE[3])
end
local function CounterTip(self)
    local T = AetherLedger_Tracker
    local stats = T.ZoneTotal()
    GameTooltip:SetOwner(self, "ANCHOR_BOTTOMLEFT")
    if self.hasGroup then
        AddGroupTip(T.GroupQuests())
    else
        GameTooltip:AddLine("Quests in this zone", GOLD[1], GOLD[2], GOLD[3])
        GameTooltip:AddLine("The numbers count your logged quests by difficulty color.", 1, 1, 1, true)
    end
    if stats.total > 0 then
        GameTooltip:AddLine(("All: %d (%d on the tracker, %d hidden by you)"):format(
            stats.total, stats.tracked, stats.hidden), 1, 1, 1)
    end
    GameTooltip:Show()
end
-- Dec 20 08:59 (user, clip 08-58-45: "the tracker tooltip is fine but the
-- summary tooltip at the bottom of it appears immediately"): it waits like
-- the quests' reward card, 0.7 s with the mouse resting on it, and goes as
-- soon as the mouse leaves.
local TIP_DELAY = 0.7
local tipToken, tipWant = 0, nil
local function CounterEnter(self)
    tipToken = tipToken + 1
    local token = tipToken
    tipWant = token
    if C_Timer and C_Timer.After then
        C_Timer.After(TIP_DELAY, function() if tipWant == token then pcall(CounterTip, self) end end)
    else
        CounterTip(self)
    end
end
local function Counter(module)
    if counter then return counter end
    local b = CreateFrame("Button", nil, module)
    b:SetSize(240, 26)
    b.line = b:CreateTexture(nil, "OVERLAY")
    b.line:SetTexture(MEDIA .. "trk_line")
    b.line:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 0.85)
    b.line:SetHeight(4)
    b.line:SetPoint("TOPLEFT", b, "TOPLEFT", -6, 0)
    b.line:SetPoint("TOPRIGHT", b, "TOPRIGHT", 6, 0)
    b.text = b:CreateFontString(nil, "OVERLAY")
    if not pcall(b.text.SetFont, b.text, FontFile("SemiBold"), 12, "") then b.text:SetFontObject("GameFontNormal") end
    b.text:SetShadowColor(0, 0, 0, 0.9); b.text:SetShadowOffset(1, -1)
    b.text:SetJustifyH("LEFT")
    b.text:SetPoint("TOPLEFT", b, "TOPLEFT", 0, -8)
    b:SetScript("OnClick", function(self)
        if not self.hasGroup then return end
        GameTooltip:Hide()
        if AetherLedger_Tracker and AetherLedger_Tracker.ToggleGroup then AetherLedger_Tracker.ToggleGroup() end
    end)
    b:SetScript("OnEnter", CounterEnter)
    b:SetScript("OnLeave", function() tipWant = nil; GameTooltip:Hide() end)
    counter = b
    return b
end
-- Placed under the lowest quest shown (or the Quests header when none is).
local function PlaceCounter(module, lowest)
    local T = AetherLedger_Tracker
    if not (T and T.GroupQuests and T.Tier and T.ZoneTotal) then return end
    local hidden, shown = T.GroupQuests()
    local enabled = Wants()
    local group = enabled and CounterText(hidden, shown)
    local all = enabled and ZoneTotalText(T.ZoneTotal())
    if not (group or all) then if counter then counter:Hide() end; return end
    local b = Counter(module)
    b.hasGroup = not not group
    b:SetHeight(group and all and 40 or 26)
    b.text:SetText(group and all and (group .. "\n" .. all) or group or all)
    b:ClearAllPoints()
    local anchor = lowest or module.Header
    if anchor then b:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", lowest and 0 or 6, -8) end
    b:Show()
end
AetherLedger_TrackerCounterText = CounterText   -- for tests

local function PaintModule(module)
    if not module then return end
    StyleHeader(module.Header)
    local blocks = module.usedBlocks
    if type(blocks) ~= "table" then return end
    local firstElsewhere, firstTop, lowest, lowestBottom
    local function One(block)
        HookBlock(block); Paint(block)
        local id = tonumber(block.id)
        if block.IsShown and block:IsShown() then
            local bottom = block.GetBottom and block:GetBottom()
            if bottom and (not lowestBottom or bottom < lowestBottom) then lowest, lowestBottom = block, bottom end
        end
        if id and AetherLedger_Tracker and AetherLedger_Tracker.ElsewhereZone and AetherLedger_Tracker.ElsewhereZone(id)
            and not (AetherLedger_Tracker.Selected and AetherLedger_Tracker.Selected() == id)     -- on top, above the line
            and block.IsShown and block:IsShown() then
            local top = block.GetTop and block:GetTop()
            if top and (not firstTop or top > firstTop) then firstElsewhere, firstTop = block, top end
        end
    end
    -- usedBlocks is keyed by template, then by id (or a flat list on some versions).
    for _, v in pairs(blocks) do
        if type(v) == "table" and v.HeaderText then
            One(v)
        elseif type(v) == "table" then
            for _, block in pairs(v) do
                if type(block) == "table" and block.HeaderText then One(block) end
            end
        end
    end
    Divider(module, firstElsewhere)
    if module == _G.QuestObjectiveTracker then
        pcall(PlaceCounter, module, lowest)
        local below = (counter and counter:IsShown() and counter) or lowest or module.Header
        -- new recipes and spells at your trainer (Dec 28, AetherLedger_Trainers)
        if AetherLedger_Trainers and AetherLedger_Trainers.PlaceFrom then
            local ok, under = pcall(AetherLedger_Trainers.PlaceFrom, module, below)
            if ok and under then below = under
            elseif not ok and AetherHub_RecordError then pcall(AetherHub_RecordError, "Caught error", "trainer lines: " .. tostring(under)) end
        end
        -- the boss checklist goes under the counter (Ledger 1.27.0, AetherLedger_Dungeon)
        if AetherLedger_Dungeon and AetherLedger_Dungeon.PlaceFrom then
            pcall(AetherLedger_Dungeon.PlaceFrom, module, below)
        end
    end
end

function AetherLedger_TrackerRepaint() if _G.QuestObjectiveTracker then PaintModule(_G.QuestObjectiveTracker) end end

-- ------------------------------------------
-- Wiring
-- ------------------------------------------
local MODULES = { "QuestObjectiveTracker", "CampaignQuestObjectiveTracker", "WorldQuestObjectiveTracker",
    "BonusObjectiveTracker", "AchievementObjectiveTracker", "ScenarioObjectiveTracker",
    "ProfessionsRecipeTracker", "MonthlyActivitiesObjectiveTracker", "AdventureObjectiveTracker",
    "InitiativeTasksObjectiveTracker" }

local installed = false
local function Install()
    if not Wants() then return end
    InstallJournal()
    if installed then return end
    local container = _G.ObjectiveTrackerFrame
    if not container then return end
    installed = true
    ApplyFonts()
    -- Hide "All Objectives": invisible and unclickable. Blizzard keeps its space.
    local top = container.Header
    if top then
        top:SetAlpha(0)
        for _, key in ipairs({ "MinimizeButton", "FilterButton" }) do
            local b = rawget(top, key) or top[key]
            if type(b) == "table" and b.EnableMouse then b:EnableMouse(false) end
        end
    end
    for _, name in ipairs(MODULES) do
        local module = _G[name]
        if module and module.Update then
            hooksecurefunc(module, "Update", function(self) pcall(PaintModule, self) end)
            pcall(PaintModule, module)
        end
    end
    if ObjectiveTrackerManager and ObjectiveTrackerManager.SetTextSize then
        hooksecurefunc(ObjectiveTrackerManager, "SetTextSize", function() pcall(ApplyFonts) end)
    end
end

-- ------------------------------------------
-- Directions button (user, Dec 8 16:34: "If closed, or when it disappears,
-- there needs to be a way to recall the directions window")
-- ------------------------------------------
-- A small gold "Directions" on the Quests header, left of its fold button:
-- shown once you've had directions, their window isn't open, and you haven't
-- ended them. Click:
-- the window again (re-planned from where you are when it was closed).
local dirBtn
local function DirectionsButton()
    if dirBtn then return dirBtn end
    local module = _G.QuestObjectiveTracker
    local header = module and module.Header
    if not header then return nil end
    local b = CreateFrame("Button", nil, header)
    b:SetSize(70, 16)
    local anchor = header.MinimizeButton
    if anchor then b:SetPoint("RIGHT", anchor, "LEFT", -6, 0) else b:SetPoint("RIGHT", header, "RIGHT", -24, 0) end
    b:SetFrameLevel((header:GetFrameLevel() or 1) + 5)
    local fs = b:CreateFontString(nil, "OVERLAY")
    if not pcall(fs.SetFont, fs, FontFile("SemiBold"), 11, "") then fs:SetFontObject("GameFontNormalSmall") end
    fs:SetPoint("RIGHT", 0, 0)
    fs:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
    fs:SetShadowColor(0, 0, 0, 1); fs:SetShadowOffset(1, -1)
    fs:SetText("Directions")
    b.text = fs
    b:SetScript("OnClick", function()
        if AetherLedger_Travel and AetherLedger_Travel.Reopen then AetherLedger_Travel.Reopen() end
    end)
    b:SetScript("OnEnter", function(self)
        fs:SetTextColor(1, 1, 1)                         -- white on hover (gold is the only yellow)
        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
        GameTooltip:AddLine("Directions", GOLD[1], GOLD[2], GOLD[3])
        GameTooltip:AddLine("Brings back the directions window. Closed ones are planned again from where you are. Also /ledger dir.", 1, 1, 1, true)
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() fs:SetTextColor(GOLD[1], GOLD[2], GOLD[3]); GameTooltip:Hide() end)
    local t = 0
    b:SetScript("OnUpdate", function(self, dt)
        t = t + (dt or 0)
        if t < 0.5 then return end
        t = 0
        local T = AetherLedger_Travel
        local want = T and T.HasDirections and T.HasDirections() and not (T.IsOpen and T.IsOpen())
        self.text:SetAlpha(want and 1 or 0)
        self:EnableMouse(want and true or false)
    end)
    dirBtn = b
    return b
end
AetherLedger_TrackerDirections = DirectionsButton     -- for tests

local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_LOGIN")
f:RegisterEvent("ADDON_LOADED")
f:SetScript("OnEvent", function(_, event, name)
    if event == "PLAYER_LOGIN" or name == "Blizzard_ObjectiveTracker" then
        pcall(DirectionsButton)
        local ok, err = pcall(Install)
        if not ok then print("|cff4da6ffAetherLedger:|r couldn't restyle the quest tracker: " .. tostring(err)) end
    elseif not journalHooked and type(_G.QuestLogQuests_Update) == "function" and Wants() then
        InstallJournal()
    end
end)

-- Paint again now (the hand-in list was just worked out; without this the
-- gold line waited for the tracker's next update, a few seconds after a
-- /reload, user Nov 25).
local function Repaint()
    if not installed then return end
    for _, name in ipairs(MODULES) do
        local module = _G[name]
        if module then pcall(PaintModule, module) end
    end
end

AetherLedger_TrackerLook = { Install = Install, IsYellow = IsYellow, Repaint = Repaint }
