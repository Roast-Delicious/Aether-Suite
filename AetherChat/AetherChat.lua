-- AetherChat: Blizzard's chat window with the Aether look, sized to fit the
-- space beside your action bars. Only changes how chat looks and where it
-- sits; chat itself (channels, tabs, settings) is still Blizzard's.

local ADDON = ...
local PREFIX = "|cff4da6ffAetherChat:|r "
local function Print(msg) print(PREFIX .. msg) end

local defaults = {
    fit         = true,   -- fill the space between the screen's left edge and your bars
    fontSize    = nil,    -- set on first run: one step smaller than Blizzard's size
    trim        = true,   -- Aether panel behind the chat
    hideButtons = true,   -- hide the voice, channel and emote buttons beside chat
    slimEdit    = true,   -- slim typing line that shows only while you type
    copyButton  = true,   -- a small copy button on the chat while you hover it
}

local db
local GAP = 4        -- space between the chat panel and the bar panels (same as between bars)
local MARGIN = 6     -- space from the screen's left edge
local TAB_H = 26     -- room above the chat text for the tabs (if it can't be measured)
local TAB_MIN = 16   -- never less than this
local INSET = 8      -- room inside the panel around the text

-- ==========================================
-- HELPERS
-- ==========================================
local hiddenHooked = {}
-- Hide a texture or frame, and keep it hidden if Blizzard shows it again.
local function Bury(obj)
    if type(obj) ~= "table" or not obj.Hide or (obj.IsForbidden and obj:IsForbidden()) then return end
    obj:Hide()
    if not hiddenHooked[obj] then
        hiddenHooked[obj] = true
        hooksecurefunc(obj, "Show", function(self)
            if hiddenHooked[self] == true then self:Hide() end
        end)
    end
    hiddenHooked[obj] = true
end
local function Unbury(obj)
    if type(obj) == "table" and hiddenHooked[obj] then hiddenHooked[obj] = "off"; obj:Show() end
end

-- Same see-through level as AetherMeter's window out of combat (else 20%).
-- AetherHub keeps it (AetherPanels) so it works without the meter too.
local function PanelAlpha()
    local m = type(_G.AetherPanels) == "table" and _G.AetherPanels or _G.AetherMeterDB
    local a = type(m) == "table" and tonumber(m.opacityOutCombat)
    return a and math.max(0, math.min(1, a)) or 0.2
end

local function Chat() return _G.ChatFrame1 end

local function ChatFrames()
    local list = {}
    for i = 1, (NUM_CHAT_WINDOWS or 10) do
        local cf = _G["ChatFrame" .. i]
        if cf then list[#list + 1] = cf end
    end
    return list
end

-- ==========================================
-- AETHER PANEL
-- ==========================================
-- The same frame as the action bars: AetherMeter's window color, blue frame,
-- soft glow and gold corners, all faded to the meter's out-of-combat level.
local panel
local function MakePanel()
    local p = CreateFrame("Frame", "AetherChatPanel", UIParent)
    p:SetFrameStrata("BACKGROUND")
    p:SetFrameLevel(1)
    p.soft = {}
    local function Rect(layer, sub, r, g, b, base)
        local t = p:CreateTexture(nil, layer, nil, sub)
        t:SetColorTexture(r, g, b, base)
        p.soft[#p.soft + 1] = { t, r, g, b, base }
        return t
    end
    Rect("BACKGROUND", 0, 0.05, 0.05, 0.05, 1):SetAllPoints()
    for _, spec in ipairs({ { 0, 1, 1 }, { -3, 3, 0.12 }, { 3, 1, 0.3 } }) do
        local inset, w, a = spec[1], spec[2], spec[3]
        local top = Rect("BORDER", 0, 0.3, 0.7, 1, a)
        top:SetPoint("TOPLEFT", inset, -inset); top:SetPoint("TOPRIGHT", -inset, -inset); top:SetHeight(w)
        local bottom = Rect("BORDER", 0, 0.3, 0.7, 1, a)
        bottom:SetPoint("BOTTOMLEFT", inset, inset); bottom:SetPoint("BOTTOMRIGHT", -inset, inset); bottom:SetHeight(w)
        local left = Rect("BORDER", 0, 0.3, 0.7, 1, a)
        left:SetPoint("TOPLEFT", inset, -inset); left:SetPoint("BOTTOMLEFT", inset, inset); left:SetWidth(w)
        local right = Rect("BORDER", 0, 0.3, 0.7, 1, a)
        right:SetPoint("TOPRIGHT", -inset, -inset); right:SetPoint("BOTTOMRIGHT", -inset, inset); right:SetWidth(w)
    end
    -- gold corners: thick on the border, with a fine echo just inside
    for _, corner in ipairs({ "TOPLEFT", "TOPRIGHT", "BOTTOMLEFT", "BOTTOMRIGHT" }) do
        local ix = corner:find("LEFT") and 1 or -1
        local iy = corner:find("TOP") and -1 or 1
        local across = Rect("OVERLAY", 6, 1, 0.69, 0, 1)
        across:SetSize(10, 2); across:SetPoint(corner, p, corner, 0, 0)
        local down = Rect("OVERLAY", 6, 1, 0.69, 0, 1)
        down:SetSize(2, 10); down:SetPoint(corner, p, corner, 0, 0)
        local fineA = Rect("OVERLAY", 6, 1, 0.69, 0, 0.9)
        fineA:SetSize(6, 1); fineA:SetPoint(corner, p, corner, ix * 3, iy * 3)
        local fineD = Rect("OVERLAY", 6, 1, 0.69, 0, 0.9)
        fineD:SetSize(1, 6); fineD:SetPoint(corner, p, corner, ix * 3, iy * 3)
    end
    -- a thin blue line under the tabs
    local line = Rect("BORDER", 1, 0.3, 0.7, 1, 0.5)
    line:SetHeight(1)
    p.tabLine = line
    p:Hide()
    return p
end

local function SoftenPanel(a)
    if not panel or panel.softAlpha == a then return end
    panel.softAlpha = a
    for _, e in ipairs(panel.soft) do e[1]:SetColorTexture(e[2], e[3], e[4], e[5] * a) end
end

-- ==========================================
-- WHERE THE CHAT GOES
-- ==========================================
-- The space between the screen's left edge and the bar panels, as tall as the
-- whole block of bars (so chat and a docked AetherMeter match on both sides).
local function FitRect()
    local panels = AetherBars_PanelRects and AetherBars_PanelRects()
    if not panels or #panels == 0 then return nil end
    local minL, top, bottom
    for _, r in ipairs(panels) do
        minL = math.min(minL or math.huge, r.L)
        top = math.max(top or -math.huge, r.T)
        bottom = math.min(bottom or math.huge, r.B)
    end
    local left, right = MARGIN, minL - GAP
    if right - left < 220 or top - bottom < 90 then return nil end   -- too small to read
    return math.floor(left + 0.5), math.floor(right + 0.5), math.floor(bottom + 0.5), math.floor(top + 0.5)
end

-- A chat tab's name (a FontString), or nil.
local function TabText(tab)
    if not tab then return end
    local fs = tab.Text
    if type(fs) ~= "table" and tab.GetFontString then fs = tab:GetFontString() end
    if type(fs) == "table" and fs.GetTop then return fs end
end

-- How much room the tabs need above the chat text, measured from Blizzard's
-- own layout. Compact: up to the top of the tab names (plus a little), not
-- the top of Blizzard's tall tabs, so there's no empty band above the names.
local TAB_PAD = 5    -- room above the tab names
local tabRoom
local function TabRoom()
    if tabRoom then return tabRoom end
    local cf, tab = Chat(), _G.ChatFrame1Tab
    if cf and tab and cf:GetTop() then
        local s = cf:GetEffectiveScale() / UIParent:GetEffectiveScale()
        local fs = TabText(tab)
        local ref = (fs and fs:GetTop()) and fs or (tab:GetTop() and tab)
        if ref then
            local need = (ref:GetTop() * ref:GetEffectiveScale() / UIParent:GetEffectiveScale()) - cf:GetTop() * s
            if ref == fs then need = need + TAB_PAD else need = need + 2 end
            if need > 0 and need < 60 then tabRoom = math.max(TAB_MIN, math.ceil(need)) end
        end
    end
    return tabRoom or TAB_H
end

local placing = false
local placed      -- the panel rect we last placed the chat in
-- Extra room to take off the left edge of the text (normally 0; /achat inset N).
local function TextInset()
    return db and tonumber(db.textInset) or 0
end

local function UI(frame, edge)   -- a frame's edge in UIParent units
    local v = frame and frame["Get" .. edge] and frame["Get" .. edge](frame)
    return v and v * frame:GetEffectiveScale() / UIParent:GetEffectiveScale()
end

local function PlaceChat(l, r, b, t)
    local cf = Chat()
    if not cf then return end
    local k = UIParent:GetEffectiveScale() / cf:GetEffectiveScale()
    local inset = TextInset()
    placing = true
    -- Blizzard keeps chat windows a good way in from the screen's edges
    -- (room for its old button column). That's what pushed the text right;
    -- inside the panel, let the chat sit where we put it.
    if cf.SetClampRectInsets then cf:SetClampRectInsets(0, 0, 0, 0) end
    cf:ClearAllPoints()
    cf:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", (l + INSET - inset) * k, (b + INSET) * k)
    cf:SetSize((r - l - INSET * 2 + inset) * k, (t - b - INSET - TabRoom()) * k)
    placing = false
end

-- Panel around the chat when it isn't fitted to the bars: wraps the text and tabs.
local function WrapRect()
    local cf = Chat()
    if not cf or not cf:GetLeft() then return nil end
    local s = cf:GetEffectiveScale() / UIParent:GetEffectiveScale()
    return cf:GetLeft() * s + TextInset() - INSET, cf:GetRight() * s + INSET, cf:GetBottom() * s - INSET, cf:GetTop() * s + TabRoom()
end

local function Layout()
    if not db then return end
    local l, r, b, t
    if db.fit then
        l, r, b, t = FitRect()
        if l and (not placed or placed[1] ~= l or placed[2] ~= r or placed[3] ~= b or placed[4] ~= t) then
            placed = { l, r, b, t }
            PlaceChat(l, r, b, t)
        elseif not l then
            placed = nil
        end
    end
    if not l then l, r, b, t = WrapRect() end
    panel = panel or MakePanel()
    if db.trim and l then
        panel:ClearAllPoints()
        panel:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", l, b)
        panel:SetSize(r - l, t - b)
        panel.tabLine:ClearAllPoints()
        panel.tabLine:SetPoint("TOPLEFT", panel, "TOPLEFT", 4, -(TabRoom() - 2))
        panel.tabLine:SetPoint("TOPRIGHT", panel, "TOPRIGHT", -4, -(TabRoom() - 2))
        panel:Show()
    else
        panel:Hide()
    end
end

-- ==========================================
-- CLEANUP: BACKGROUNDS, BUTTONS, TABS, TYPING LINE
-- ==========================================
local function StripChatArt(cf)
    local name = cf:GetName()
    for _, tex in ipairs(CHAT_FRAME_TEXTURES or {}) do Bury(_G[name .. tex]) end
    if cf.Background then Bury(cf.Background) end
    Bury(_G[name .. "ButtonFrame"] or cf.buttonFrame)
end

local BUTTONS = {
    "ChatFrameMenuButton", "ChatFrameChannelButton", "ChatFrameToggleVoiceDeafenButton",
    "ChatFrameToggleVoiceMuteButton", "QuickJoinToastButton", "TextToSpeechButton",
}
local function ApplyButtons()
    for _, n in ipairs(BUTTONS) do
        local b = _G[n]
        if b then
            if db.hideButtons then Bury(b) else Unbury(b) end
        end
    end
end

-- Flat tabs: Blizzard's tab art hidden, our dark strip behind, and a gold
-- underline under the tab you're on.
local function StyleTab(cf)
    local tab = _G[cf:GetName() .. "Tab"]
    if not tab or tab.aetherStyled then return tab end
    tab.aetherStyled = true
    for _, r in ipairs({ tab:GetRegions() }) do
        if r:IsObjectType("Texture") and r ~= tab.glow and r ~= _G[tab:GetName() .. "Glow"] then Bury(r) end
    end
    local bg = tab:CreateTexture(nil, "BACKGROUND", nil, -8)
    local fs = TabText(tab)
    if fs then      -- just behind the name: the tab's empty top is outside the panel now
        bg:SetPoint("BOTTOMLEFT", 2, 2); bg:SetPoint("BOTTOMRIGHT", -2, 2)
        bg:SetPoint("TOP", fs, "TOP", 0, 3)
    else
        bg:SetPoint("TOPLEFT", 2, -6); bg:SetPoint("BOTTOMRIGHT", -2, 2)
    end
    bg:SetColorTexture(0.05, 0.05, 0.05, 0.6)
    tab.aetherBg = bg
    local under = tab:CreateTexture(nil, "OVERLAY")
    under:SetPoint("BOTTOMLEFT", 6, 2); under:SetPoint("BOTTOMRIGHT", -6, 2)
    under:SetHeight(2)
    under:SetColorTexture(1, 0.69, 0, 1)
    under:Hide()
    tab.aetherUnder = under
    return tab
end

local function SelectedChat()
    local dock = _G.GeneralDockManager
    return (dock and dock.selected) or _G.SELECTED_CHAT_FRAME or Chat()
end

-- Tab names in Aether gold (Blizzard colors them its own yellow): the tab
-- you're on full strength, the others dimmed.
local function ColorTab(tab, selected)
    local fs = TabText(tab)
    if not fs or not fs.SetTextColor then return end
    if selected then fs:SetTextColor(1, 0.69, 0) else fs:SetTextColor(0.6, 0.41, 0) end
end

local function UpdateTabs()
    local sel = SelectedChat()
    for _, cf in ipairs(ChatFrames()) do
        local tab = StyleTab(cf)
        if tab and tab.aetherUnder then tab.aetherUnder:SetShown(cf == sel) end
        ColorTab(tab, cf == sel)
    end
end

local function StyleEditBox(eb)
    if not eb or eb.aetherStyled then return end
    eb.aetherStyled = true
    for _, r in ipairs({ eb:GetRegions() }) do
        if r:IsObjectType("Texture") then Bury(r) end
    end
    local bg = eb:CreateTexture(nil, "BACKGROUND", nil, -8)
    bg:SetAllPoints()
    bg:SetColorTexture(0.05, 0.05, 0.05, 0.9)
    local line = eb:CreateTexture(nil, "BORDER")
    line:SetPoint("TOPLEFT"); line:SetPoint("TOPRIGHT"); line:SetHeight(1)
    line:SetColorTexture(0.3, 0.7, 1, 0.9)
end

-- The typing line sits over the bottom of the chat, inside the panel.
local placingEdit = false
local function PlaceEditBox(eb, cf)
    if not db.slimEdit or not eb or not cf then return end
    placingEdit = true
    eb:ClearAllPoints()
    eb:SetPoint("BOTTOMLEFT", cf, "BOTTOMLEFT", -4, -4)
    eb:SetPoint("BOTTOMRIGHT", cf, "BOTTOMRIGHT", 4, -4)
    eb:SetHeight(22)
    placingEdit = false
end

local function SetupEditBoxes()
    for _, cf in ipairs(ChatFrames()) do
        local eb = _G[cf:GetName() .. "EditBox"] or cf.editBox
        if eb and not eb.aetherHooked then
            eb.aetherHooked = true
            if db.slimEdit then StyleEditBox(eb) end
            hooksecurefunc(eb, "SetPoint", function(self)
                if not placingEdit and db.slimEdit then PlaceEditBox(self, cf) end
            end)
            PlaceEditBox(eb, cf)
            if db.slimEdit and not eb:HasFocus() then eb:Hide() end
            -- Blizzard shows the typing line again on its own (with the
            -- "Classic" chat style it stays up all the time, over the newest
            -- line). Hide it whenever it shows up without you typing in it.
            eb:HookScript("OnShow", function(self)
                if not db.slimEdit then return end
                C_Timer.After(0, function()
                    if self:IsShown() and not self:HasFocus() then self:Hide() end
                end)
            end)
        end
    end
end

-- ==========================================
-- FONT SIZE
-- ==========================================
local function ApplyFont()
    if not db.fontSize then return end
    for _, cf in ipairs(ChatFrames()) do
        if FCF_SetChatWindowFontSize then
            pcall(FCF_SetChatWindowFontSize, nil, cf, db.fontSize)
        else
            local font, _, flags = cf:GetFont()
            if font then cf:SetFont(font, db.fontSize, flags) end
        end
    end
end

-- ==========================================
-- SETUP AND UPDATES
-- ==========================================
local function ApplyAll()
    for _, cf in ipairs(ChatFrames()) do
        StripChatArt(cf)
        StyleTab(cf)
    end
    ApplyButtons()
    SetupEditBoxes()
    ApplyFont()
    placed = nil
    Layout()
    UpdateTabs()
end

local hooked = false
local function HookBlizzard()
    if hooked then return end
    hooked = true
    local cf = Chat()
    -- Blizzard (Edit Mode, dock updates) moves the chat now and then: put it back.
    if cf then
        hooksecurefunc(cf, "SetPoint", function()
            if not placing and db and db.fit and placed then
                -- placed can be cleared before the next frame (a loading
                -- screen re-runs the layout), so re-check it when the timer
                -- fires and skip if it's gone or changed.
                local p = placed
                C_Timer.After(0, function()
                    if placed == p and db and db.fit and not placing then
                        PlaceChat(p[1], p[2], p[3], p[4])
                    end
                end)
            end
        end)
    end
    if ChatEdit_DeactivateChat then
        hooksecurefunc("ChatEdit_DeactivateChat", function(eb)
            if db and db.slimEdit and eb and eb.aetherHooked then eb:Hide() end
        end)
    end
    if ChatEdit_ActivateChat then
        hooksecurefunc("ChatEdit_ActivateChat", function(eb)
            if db and db.slimEdit and eb then
                local owner = eb.chatFrame or Chat()
                PlaceEditBox(eb, owner)
            end
        end)
    end
    if FCF_Tab_OnClick then hooksecurefunc("FCF_Tab_OnClick", function() C_Timer.After(0, UpdateTabs) end) end
    if FCFTab_UpdateColors then hooksecurefunc("FCFTab_UpdateColors", function() UpdateTabs() end) end
    if FCF_OpenTemporaryWindow then
        hooksecurefunc("FCF_OpenTemporaryWindow", function() C_Timer.After(0, ApplyAll) end)
    end
end

-- ==========================================
-- COPY CHAT
-- ==========================================
-- WoW can't select text in chat, so a small button (shown while you hover
-- the chat) opens the open tab's text in an Aether window, ready for
-- Ctrl+A, Ctrl+C. Colors, links and icons are taken out so it pastes clean.
-- Midnight's limits (WoW Forever 1.60): lines from inside instances can be
-- "secret" to addons; those are skipped and counted.
local AetherDecorate = AetherHub_Decorate or function() end   -- the one Aether window frame (AetherHub)
local AetherCloseButton = AetherHub_CloseButton or function(p)   -- the one Aether close button (AetherHub)
    local b = CreateFrame("Button", nil, p); b:SetSize(18, 18); b:SetPoint("TOPRIGHT", p, "TOPRIGHT", -6, -6)
    b:SetScript("OnClick", function() p:Hide() end); return b
end

local copyWin, copyBtn

local function Plain(text)
    text = text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
    text = text:gsub("|H.-|h(.-)|h", "%1")          -- links: keep the shown text
    text = text:gsub("|T.-|t", ""):gsub("|A.-|a", "")   -- icons
    text = text:gsub("|K.-|k", "?")                  -- protected names (Battle.net)
    text = text:gsub("  +", " ")                     -- a removed icon leaves a double space
    return text
end

-- The lines of a chat tab, oldest first; secret or unreadable lines skipped.
local function ChatLines(cf)
    local out, skipped = {}, 0
    if not (cf and cf.GetNumMessages and cf.GetMessageInfo) then return out, -1 end
    local n = cf:GetNumMessages() or 0
    for i = 1, n do
        local ok, text = pcall(cf.GetMessageInfo, cf, i)
        local secret = ok and issecretvalue and issecretvalue(text)
        if ok and not secret and type(text) == "string" then
            local ok2, plain = pcall(Plain, text)
            if ok2 then out[#out + 1] = plain else skipped = skipped + 1 end
        else
            skipped = skipped + 1
        end
    end
    return out, skipped
end

local function SmallButton(parent, size)
    local b = CreateFrame("Button", nil, parent, "BackdropTemplate")
    b:SetSize(size, size)
    if b.SetBackdrop then
        b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        b:SetBackdropColor(0.075, 0.157, 0.29, 0.95)      -- Aether navy
        b:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)       -- Aether blue
    end
    b:SetScript("OnEnter", function(self) if self.SetBackdropBorderColor then self:SetBackdropBorderColor(0.55, 0.8, 1, 1) end end)
    b:SetScript("OnLeave", function(self) if self.SetBackdropBorderColor then self:SetBackdropBorderColor(0.3, 0.65, 1, 0.9) end end)
    return b
end

local function MakeCopyWindow()
    local w = CreateFrame("Frame", "AetherChatCopy", UIParent, "BackdropTemplate")
    w:SetSize(560, 360)
    w:SetPoint("CENTER", UIParent, "CENTER", 0, 60)
    w:SetFrameStrata("DIALOG")
    w:SetMovable(true); w:EnableMouse(true); w:SetClampedToScreen(true)
    w:RegisterForDrag("LeftButton")
    w:SetScript("OnDragStart", w.StartMoving)
    w:SetScript("OnDragStop", w.StopMovingOrSizing)
    if w.SetBackdrop then
        w:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        w:SetBackdropColor(0.05, 0.05, 0.05, 0.95)
        w:SetBackdropBorderColor(0.3, 0.7, 1, 1)
    end
    AetherDecorate(w, 24)
    if AetherHub_ReadingPane then AetherHub_ReadingPane(w) end   -- text on a soft-edged pane, the mist around it (Dec 15)
    w.aetherResize = true   -- a text list: the grip sizes the window, not the text
    if AetherSkins_Grip then AetherSkins_Grip(w) end   -- corner grip: drag to size it (AetherSkins)
    w:Hide()
    tinsert(UISpecialFrames, "AetherChatCopy")      -- Esc closes it
    w.title = w:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    w.title:SetPoint("TOP", w, "TOP", 0, -6)
    w.title:SetTextColor(1, 0.69, 0)
    local close = AetherCloseButton(w)   -- the one Aether close button (Dec 15)
    w.note = w:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    w.note:SetPoint("TOPLEFT", 14, -32)
    w.note:SetPoint("TOPRIGHT", -14, -32)
    w.note:SetJustifyH("LEFT")
    w.note:SetTextColor(0.7, 0.72, 0.78)
    local box = CreateFrame("Frame", nil, w, "BackdropTemplate")
    box:SetPoint("TOPLEFT", 10, -50)
    box:SetPoint("BOTTOMRIGHT", -10, 10)
    if box.SetBackdrop then
        box:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        box:SetBackdropColor(0.03, 0.045, 0.085, 1)
        box:SetBackdropBorderColor(0.3, 0.65, 1, 0.8)
    end
    local scroll = CreateFrame("ScrollFrame", nil, box)
    scroll:SetPoint("TOPLEFT", 6, -6)
    scroll:SetPoint("BOTTOMRIGHT", -6, 6)
    scroll:EnableMouseWheel(true)
    scroll:SetScript("OnMouseWheel", function(self, d)
        local max = self:GetVerticalScrollRange() or 0
        self:SetVerticalScroll(math.max(0, math.min(max, self:GetVerticalScroll() - d * 40)))
    end)
    local edit = CreateFrame("EditBox", nil, scroll)
    edit:SetMultiLine(true)
    edit:SetAutoFocus(false)
    edit:SetFontObject("ChatFontNormal")
    edit:SetWidth(520)
    edit:SetScript("OnEscapePressed", function() w:Hide() end)
    -- read-only: typing puts the text back
    edit:SetScript("OnTextChanged", function(self, user) if user and w.text then self:SetText(w.text); self:HighlightText() end end)
    scroll:SetScrollChild(edit)
    scroll:SetScript("OnSizeChanged", function(self, sw) if sw and sw > 40 then edit:SetWidth(sw - 6) end end)
    box:SetScript("OnMouseDown", function() edit:SetFocus() end)
    w.edit, w.scroll = edit, scroll
    return w
end

local function OpenCopy()
    local cf = (SelectedChat and SelectedChat()) or Chat()
    local lines, skipped = ChatLines(cf)
    copyWin = copyWin or MakeCopyWindow()
    local tab = cf and _G[cf:GetName() .. "Tab"]
    local name = tab and tab.GetText and tab:GetText() or "Chat"
    copyWin.title:SetText("Copy Chat: " .. name)
    local note = "Press Ctrl+A, then Ctrl+C. Esc closes."
    if skipped == -1 then note = "This chat tab can't be read."
    elseif skipped > 0 then note = note .. "  " .. skipped .. " line" .. (skipped == 1 and "" or "s") .. " couldn't be read (inside instances WoW hides chat from addons)." end
    copyWin.note:SetText(note)
    copyWin.text = table.concat(lines, "\n")
    copyWin.edit:SetText(copyWin.text)
    copyWin:Show()
    copyWin.edit:SetFocus()
    copyWin.edit:HighlightText()
    C_Timer.After(0, function()     -- newest lines are at the bottom: start there
        if copyWin.scroll then copyWin.scroll:SetVerticalScroll(copyWin.scroll:GetVerticalScrollRange() or 0) end
    end)
end
AetherChat_OpenCopy = OpenCopy

local function MakeCopyButton()
    local b = SmallButton(UIParent, 18)
    b:SetFrameStrata("MEDIUM")
    -- the icon: two overlapping pages (thin light outlines; the front one
    -- filled navy so it sits on top of the back one)
    local function Line(x, y, w, h, a, layer)
        local t = b:CreateTexture(nil, layer or "OVERLAY")
        t:SetColorTexture(0.9, 0.93, 1, a)
        t:SetPoint("TOPLEFT", b, "TOPLEFT", x, -y)
        t:SetSize(w, h)
        return t
    end
    local function Page(x, y, a)
        Line(x, y, 8, 1, a); Line(x, y + 9, 8, 1, a); Line(x, y, 1, 10, a); Line(x + 7, y, 1, 10, a)
    end
    Page(3, 2, 0.55)                                              -- back page
    Line(7, 5, 8, 10, 1, "ARTWORK"):SetColorTexture(0.075, 0.157, 0.29, 1)
    Page(7, 5, 1)                                                 -- front page
    b:SetScript("OnClick", OpenCopy)
    b:HookScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:SetText("Copy Chat")
        GameTooltip:AddLine("Opens this tab's text so you can copy it.", 1, 1, 1, true)
        GameTooltip:Show()
    end)
    b:HookScript("OnLeave", function() GameTooltip:Hide() end)
    b:Hide()
    return b
end

-- Shown while you hover the chat (or the button itself).
local function UpdateCopyButton()
    if not db then return end
    local cf = Chat()
    if not db.copyButton or not cf then if copyBtn then copyBtn:Hide() end; return end
    copyBtn = copyBtn or MakeCopyButton()
    local sel = (SelectedChat and SelectedChat()) or cf
    if copyBtn.owner ~= sel then
        copyBtn.owner = sel
        copyBtn:ClearAllPoints()
        copyBtn:SetPoint("TOPRIGHT", sel, "TOPRIGHT", -2, -2)
    end
    local over = (cf:IsMouseOver() or (sel.IsMouseOver and sel:IsMouseOver()) or copyBtn:IsMouseOver()) and true or false
    copyBtn:SetShown(over)
end

-- Solid while you're using it (mouse over the chat, its tabs, or typing).
local function InUse()
    local cf = Chat()
    if not cf then return false end
    if cf:IsMouseOver() or (panel and panel:IsShown() and panel:IsMouseOver()) then return true end
    for _, f in ipairs(ChatFrames()) do
        local eb = _G[f:GetName() .. "EditBox"]
        if eb and eb:IsShown() and eb:HasFocus() then return true end
    end
    return false
end

local tick, current, layoutTick = 0, nil, 0
local function OnUpdate(_, dt)
    if not db then return end
    tick = tick + dt
    if tick < 0.1 then return end
    local step = tick
    tick = 0
    UpdateCopyButton()
    local want = InUse() and math.max(PanelAlpha(), 0.85) or PanelAlpha()
    current = current or want
    if current ~= want then
        local speed = step / 0.25   -- quarter-second fade
        if current < want then current = math.min(want, current + speed) else current = math.max(want, current - speed) end
        SoftenPanel(current)
    elseif panel and panel.softAlpha ~= current then
        SoftenPanel(current)
    end
    -- Re-fit twice a second (cheap) so the chat follows the bars after Align.
    layoutTick = layoutTick + step
    if layoutTick >= 0.5 then
        layoutTick = 0
        Layout()
        UpdateTabs()
    end
end

-- Follow the bars the moment they move (AetherBars calls this).
AetherBars_Listeners = AetherBars_Listeners or {}
table.insert(AetherBars_Listeners, function()
    if db and hooked then placed = nil; Layout() end
end)

local f = CreateFrame("Frame")
f:RegisterEvent("ADDON_LOADED")
f:RegisterEvent("PLAYER_ENTERING_WORLD")
f:RegisterEvent("UPDATE_CHAT_WINDOWS")
f:SetScript("OnEvent", function(_, event, arg1)
    if event == "ADDON_LOADED" and arg1 == ADDON then
        AetherChatDB = AetherChatDB or {}
        db = AetherChatDB
        for k, v in pairs(defaults) do if db[k] == nil then db[k] = v end end
    elseif event == "PLAYER_ENTERING_WORLD" then
        if not db then return end
        if not db.fontSize and Chat() then
            local _, size = Chat():GetFont()
            db.fontSize = math.max(9, math.floor((size or 14) + 0.5) - 1)
        end
        HookBlizzard()
        ApplyAll()
        C_Timer.After(2, ApplyAll)   -- after Edit Mode and the bars have settled
        f:SetScript("OnUpdate", OnUpdate)
    elseif event == "UPDATE_CHAT_WINDOWS" and db and hooked then
        C_Timer.After(0, ApplyAll)
    end
end)

-- ==========================================
-- COMMANDS
-- ==========================================
local function OnOff(v) return v and "on" or "off" end

SLASH_AETHERCHAT1, SLASH_AETHERCHAT2 = "/aetherchat", "/achat"
SlashCmdList["AETHERCHAT"] = function(input)
    if not db then return end
    local cmd, val = strsplit(" ", strlower(strtrim(input or "")), 2)
    if cmd == "fit" then
        db.fit = (val ~= "off")
        placed = nil
        Print("Fit chat beside the bars: " .. OnOff(db.fit)
            .. (db.fit and "" or " (move it in Blizzard's Edit Mode; /reload puts Blizzard's spot back)"))
        Layout()
    elseif cmd == "now" then
        placed = nil
        Layout()
        if db.fit and not FitRect() then
            Print("Not enough room beside your bars (needs about 220 wide and 90 tall), so chat stays put.")
        else
            Print("Chat fitted.")
        end
    elseif cmd == "font" and tonumber(val) then
        db.fontSize = math.max(8, math.min(24, math.floor(tonumber(val))))
        ApplyFont()
        Print("Font size " .. db.fontSize)
    elseif cmd == "trim" then
        db.trim = (val ~= "off"); Layout(); Print("Aether panel: " .. OnOff(db.trim))
    elseif cmd == "buttons" then
        db.hideButtons = (val == "off"); ApplyButtons()
        Print("Voice, channel and emote buttons: " .. (db.hideButtons and "hidden" or "shown"))
    elseif cmd == "edit" then
        db.slimEdit = (val ~= "off")
        Print("Slim typing line only while typing: " .. OnOff(db.slimEdit) .. (db.slimEdit and "" or " (type /reload to restore Blizzard's)"))
        if db.slimEdit then SetupEditBoxes() end
    elseif cmd == "copy" then
        if val == "on" or val == "off" then
            db.copyButton = (val == "on"); UpdateCopyButton()
            Print("Copy button on hover: " .. OnOff(db.copyButton))
        else
            OpenCopy()
        end
    elseif cmd == "inset" then
        db.textInset = tonumber(val)
        placed = nil; Layout()
        Print(db.textInset and ("Text pulled left by " .. db.textInset .. " (/achat inset to undo)") or "Text inset back to normal.")
    elseif cmd == "debug" then
        local cf, dock = Chat(), _G.GeneralDockManager
        local inner = cf and cf.FontStringContainer
        Print(string.format("chat left %.0f right %.0f, text left %s, tabs left %.0f, panel %s, inset %d",
            UI(cf, "Left") or -1, UI(cf, "Right") or -1,
            type(inner) == "table" and string.format("%.0f", UI(inner, "Left") or -1) or "?",
            UI(dock, "Left") or -1,
            placed and (placed[1] .. "-" .. placed[2]) or "not fitted", TextInset()))
    elseif cmd == "reset" then
        for k, v in pairs(defaults) do db[k] = v end
        db.fontSize = nil
        Print("Settings reset. Type /reload to apply everything.")
    else
        Print("commands:")
        print("  /achat fit on|off     fit chat beside your bars (now " .. OnOff(db.fit) .. ")")
        print("  /achat now            fit it again right away")
        print("  /achat font 8-24      text size (now " .. tostring(db.fontSize) .. ")")
        print("  /achat trim on|off    Aether panel (now " .. OnOff(db.trim) .. ")")
        print("  /achat buttons on|off voice/channel/emote buttons (now " .. (db.hideButtons and "off" or "on") .. ")")
        print("  /achat edit on|off    slim typing line (now " .. OnOff(db.slimEdit) .. ")")
        print("  /achat copy           open this chat tab's text to copy")
        print("  /achat copy on|off    copy button while you hover chat (now " .. OnOff(db.copyButton) .. ")")
        print("  /achat reset          restore defaults")
    end
end
