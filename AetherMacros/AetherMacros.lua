-- AetherMacros: make a macro from one of your spells.
-- Blizzard's macro window gets a "From Spell..." button (user Dec 7, option 1
-- of mock/macro_picker.py). It opens a panel beside the window: search your
-- spells, pick one, pick a recipe, edit the preview, and save it as a general
-- or character macro (optionally straight onto your cursor for a bar).
-- Macros can only be made out of combat (CreateMacro is blocked in combat).
local ADDON = ...
local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local GOLD, BLUE, GRAY = { 1, 0.69, 0 }, { 0.3, 0.65, 1 }, { 0.45, 0.47, 0.52 }
local QUESTION_ICON = 134400        -- with #showtooltip the macro shows the spell's own icon
local NAME_MAX, BODY_MAX = 16, 255
local DEFAULTS = { enabled = true, saveTo = "general", tooltip = true }
local AUTO_REPEAT = { ["Auto Shot"] = true, ["Shoot"] = true, ["Throw"] = true }
-- Dec 8: channeled spells report no cast time, so they looked instant: Drain
-- Soul got "Then keep wanding", whose /cast !Shoot would cut the channel
-- right away (no soul shard). The game doesn't flag channels, so they're
-- listed here.
local CHANNELED = {
    ["Drain Soul"] = true, ["Drain Life"] = true, ["Drain Mana"] = true, ["Health Funnel"] = true,
    ["Rain of Fire"] = true, ["Hellfire"] = true, ["Mind Flay"] = true, ["Mind Control"] = true,
    ["Mind Vision"] = true, ["Arcane Missiles"] = true, ["Blizzard"] = true, ["Evocation"] = true,
    ["Tranquility"] = true, ["Hurricane"] = true, ["Volley"] = true, ["Eyes of the Beast"] = true,
    ["Eye of Kilrogg"] = true, ["Ritual of Summoning"] = true, ["Ritual of Doom"] = true,
}

local db
local function Say(msg) print("|cff4da6ffAetherMacros|r: " .. msg) end
local AetherButton = (AetherHub_Internal and AetherHub_Internal.AetherButton) or function(parent, name)
    local b = CreateFrame("Button", name, parent, "UIPanelButtonTemplate"); b:SetSize(100, 22); return b
end
local AetherDecorate = AetherHub_Decorate or function() end
local AetherCloseButton = AetherHub_CloseButton or function(p)   -- the one Aether close button (AetherHub)
    local b = CreateFrame("Button", nil, p); b:SetSize(18, 18); b:SetPoint("TOPRIGHT", p, "TOPRIGHT", -6, -6)
    b:SetScript("OnClick", function() p:Hide() end); return b
end

-- ==========================================
-- YOUR SPELLS
-- ==========================================
local function Subtext(id)
    if C_Spell and C_Spell.GetSpellSubtext then
        local ok, s = pcall(C_Spell.GetSpellSubtext, id)
        if ok and type(s) == "string" then return s end
    end
    if GetSpellSubtext then
        local ok, s = pcall(GetSpellSubtext, id)
        if ok and type(s) == "string" then return s end
    end
    return ""
end

local function CastTime(id)
    if C_Spell and C_Spell.GetSpellInfo then
        local ok, info = pcall(C_Spell.GetSpellInfo, id)
        if ok and type(info) == "table" then return info.castTime or 0 end
    end
    if GetSpellInfo then
        local ok, _, _, _, ct = pcall(GetSpellInfo, id)
        if ok then return ct or 0 end
    end
    return 0
end

local function Is(fnNew, fnOld, id, name)
    if fnNew then local ok, v = pcall(fnNew, id); if ok and v ~= nil then return v and true or false end end
    if fnOld then local ok, v = pcall(fnOld, name); if ok and v ~= nil then return v and true or false end end
    return false
end
local function Harmful(s) return Is(C_Spell and C_Spell.IsSpellHarmful, IsHarmfulSpell, s.id, s.name) end
local function Helpful(s) return Is(C_Spell and C_Spell.IsSpellHelpful, IsHelpfulSpell, s.id, s.name) end

local function RankNumber(rank) return tonumber((rank or ""):match("(%d+)")) or 0 end

-- Your castable spells, one entry per name (its highest rank), by name.
local function Spells()
    local out, byName = {}, {}
    local function Add(id, name, icon)
        if not id or type(name) ~= "string" or name == "" then return end
        local rank = Subtext(id)
        local n = RankNumber(rank)
        local cur = byName[name]
        if cur then
            if n > cur.rankN then cur.id, cur.icon, cur.rank, cur.rankN = id, icon or cur.icon, rank, n end
            return
        end
        local s = { id = id, name = name, icon = icon, rank = rank, rankN = n }
        byName[name] = s
        out[#out + 1] = s
    end
    local SB = C_SpellBook
    if SB and SB.GetNumSpellBookSkillLines and SB.GetSpellBookItemInfo then
        local bank = (Enum and Enum.SpellBookSpellBank and Enum.SpellBookSpellBank.Player) or 0
        local SPELL = (Enum and Enum.SpellBookItemType and Enum.SpellBookItemType.Spell) or 1
        for line = 1, SB.GetNumSpellBookSkillLines() or 0 do
            local li = SB.GetSpellBookSkillLineInfo(line)
            if li and not li.shouldHide and not li.offSpecID then
                local first = (li.itemIndexOffset or 0) + 1
                for i = first, first + (li.numSpellBookItems or 0) - 1 do
                    local it = SB.GetSpellBookItemInfo(i, bank)
                    if it and it.itemType == SPELL and not it.isPassive and not it.isOffSpec then
                        Add(it.spellID or it.actionID, it.name, it.iconID)
                    end
                end
            end
        end
    elseif GetNumSpellTabs and GetSpellTabInfo and GetSpellBookItemInfo then
        for tab = 1, GetNumSpellTabs() do
            local _, _, offset, num = GetSpellTabInfo(tab)
            for i = (offset or 0) + 1, (offset or 0) + (num or 0) do
                local kind, id = GetSpellBookItemInfo(i, "spell")
                if kind == "SPELL" and id and not (IsPassiveSpell and IsPassiveSpell(i, "spell")) then
                    local name = GetSpellBookItemName and GetSpellBookItemName(i, "spell")
                    Add(id, name, GetSpellTexture and GetSpellTexture(id))
                end
            end
        end
    end
    table.sort(out, function(a, b) return a.name < b.name end)
    for _, s in ipairs(out) do
        s.castTime = CastTime(s.id)
        s.harmful, s.helpful = Harmful(s), Helpful(s)
    end
    return out, byName
end

-- ==========================================
-- RECIPES
-- ==========================================
-- ctx: knows (names you know), petClass. Each recipe: shown for your class
-- (avail), usable for this spell (ok), and the macro lines (lines).
local function Instant(s) return (s.castTime or 0) == 0 and not AUTO_REPEAT[s.name] and not CHANNELED[s.name] end
-- Dec 8 05:57 (user: "the wand doesn't stop firing... i want to stop the
-- wand from firing, then kick off the skill"): /stopcasting only cancels a
-- cast; the wand's auto-repeat is stopped by /stopattack (Blizzard forums:
-- /stopattack shuts off Auto Shot, and players use it for wands). So wand
-- users' stop-first macros start with it. Not for hunters (it would end
-- Auto Shot). Set by Context().
local wandUser = false
-- Openers (user, Dec 10: "always open with a curse, then corruption ... I'm
-- running out of real estate"): spells cast once on each new target before
-- the main spell, the way hunters use Hunter's Mark. The macro is the known
-- /castsequence reset=target <opener>, null trick: "null" isn't a spell, so
-- after the opener the sequence stays stuck and the /cast line below it runs.
local OPENERS = {
    WARLOCK = { "Curse of the Elements", "Curse of Agony", "Curse of Weakness", "Curse of Recklessness",
                "Curse of Shadow", "Curse of Tongues", "Curse of Exhaustion", "Curse of Doom", "Immolate", "Siphon Life" },
    HUNTER = { "Hunter's Mark" },
    DRUID = { "Faerie Fire", "Faerie Fire (Feral)", "Moonfire", "Insect Swarm" },
    PRIEST = { "Shadow Word: Pain", "Vampiric Embrace" },
    WARRIOR = { "Sunder Armor", "Rend" },
    SHAMAN = { "Flame Shock" },
    MAGE = { "Fire Vulnerability" },
}
local knownOpeners = {}    -- the openers you know, in OPENERS order (set by Context)
local function OpenersFor(s)
    local list = {}
    for _, n in ipairs(knownOpeners) do if not s or n ~= s.name then list[#list + 1] = n end end
    return list
end
local RECIPES = {
    { key = "plain", label = "Plain cast", hint = "always your highest rank",
      ok = function() return true end,
      lines = function(s) return { "/cast " .. (AUTO_REPEAT[s.name] and "!" or "") .. s.name } end },
    -- Dec 8 (user: "I'd rather learn how not to interrupt spells than ...
    -- not being able to cast because of the wand"): spells with a cast time
    -- too, with a warning that a second press restarts the cast.
    { key = "opener", label = "Opener first on each target", hint = "",
      sub = "Once per target, then your main spell",
      tip = "The first press on a new target casts the opener; every press after that casts your main spell. A new target (or clicking the same one again) starts over.",
      tipSpell = true,
      avail = function() return #knownOpeners > 0 end,
      ok = function(s) return s.harmful and not AUTO_REPEAT[s.name] and #OpenersFor(s) > 0 end,
      lines = function(s, opener)
          opener = opener or OpenersFor(s)[1] or "?"
          return { "/castsequence reset=target " .. opener .. ", null", "/cast " .. s.name }
      end },
    { key = "stop", label = "Stop current cast first",
      -- Dec 8 (user's screenshot): the long hints ran over the label. Short
      -- here; the whole warning is in the row's tooltip.
      hint = function(s)
          if s and CHANNELED[s.name] then return "press once" end
          return (s and not Instant(s)) and "press once" or "stops your wand"
      end,
      tip = function(s)
          if s and CHANNELED[s.name] then return "Stops your wand, then starts the channel. Press once: a second press cuts the channel." end
          if s and not Instant(s) then return "Stops your wand, then starts the cast. Press once: a second press restarts the cast." end
          return "Stops your wand (or any cast), then casts the spell."
      end,
      ok = function(s) return not AUTO_REPEAT[s.name] end,
      lines = function(s)
          if wandUser then return { "/stopattack", "/stopcasting", "/cast " .. s.name } end
          return { "/stopcasting", "/cast " .. s.name }
      end },
    { key = "autoshot", label = "Keep Auto Shot on", hint = "fires Auto Shot after it",
      avail = function(ctx) return ctx.knows["Auto Shot"] end,
      ok = function(s) return s.harmful and not AUTO_REPEAT[s.name] end,
      lines = function(s) return { "/cast " .. s.name, "/cast !Auto Shot" } end },
    { key = "wand", label = "Then keep wanding", hint = "instant spells",
      avail = function(ctx) return ctx.knows["Shoot"] and not ctx.knows["Auto Shot"] end,
      ok = function(s) return s.harmful and Instant(s) end,
      lines = function(s) return { "/cast " .. s.name, "/cast !Shoot" } end },
    { key = "mouseover", label = "Mouseover, else target", hint = "",
      ok = function(s) return s.harmful or s.helpful end,
      lines = function(s)
          return { "/cast [@mouseover," .. (s.harmful and "harm" or "help") .. ",nodead][] " .. s.name }
      end },
    { key = "pet", label = "Send pet + cast", hint = "",
      avail = function(ctx) return ctx.petClass end,
      ok = function(s) return s.harmful end,
      lines = function(s) return { "/petattack [harm,nodead]", "/cast " .. s.name } end },
    { key = "self", label = "Alt = on yourself", hint = "helpful spells",
      ok = function(s) return s.helpful and not s.harmful end,
      lines = function(s) return { "/cast [mod:alt,@player][] " .. s.name } end },
}
local RECIPE_ROWS = 7

local function Context(byName)
    local knows = {}
    for n in pairs(byName or {}) do knows[n] = true end
    local _, class = UnitClass("player")
    local petClass = class == "HUNTER" or class == "WARLOCK" or (HasPetUI and HasPetUI() and true) or false
    wandUser = knows["Shoot"] and not knows["Auto Shot"] and true or false
    knownOpeners = {}
    for _, n in ipairs(OPENERS[class] or {}) do if knows[n] then knownOpeners[#knownOpeners + 1] = n end end
    return { knows = knows, petClass = petClass, class = class }
end

-- The recipes for your class (at most RECIPE_ROWS).
local function ClassRecipes(ctx)
    local list = {}
    for _, r in ipairs(RECIPES) do
        if not r.avail or r.avail(ctx) then list[#list + 1] = r end
        if #list == RECIPE_ROWS then break end
    end
    return list
end

local function Body(recipe, spell, tooltip, opener)
    local lines = recipe.lines(spell, opener)
    -- an opener macro shows its main spell (castsequence would show the opener)
    if tooltip then table.insert(lines, 1, recipe.tipSpell and ("#showtooltip " .. spell.name) or "#showtooltip") end
    return table.concat(lines, "\n")
end

-- A macro name: the spell's name, cut to 16 bytes on a whole character.
local function MacroName(name)
    local n = name or "Macro"
    while #n > NAME_MAX do n = n:gsub("[%z\1-\127\194-\244][\128-\191]*$", "") end
    return n
end

-- ==========================================
-- MAKING THE MACRO
-- ==========================================
local picker
local function MacroRoom(perChar)
    local g, c = GetNumMacros()
    local maxG, maxC = MAX_ACCOUNT_MACROS or 120, MAX_CHARACTER_MACROS or 18
    if perChar then return (c or 0) < maxC, maxC end
    return (g or 0) < maxG, maxG
end

local function ShowInMacroWindow(index, perChar)
    local mf = _G.MacroFrame
    if not (mf and mf.IsShown and mf:IsShown()) then return end
    pcall(function()
        if mf.ChangeTab then mf:ChangeTab(perChar and 2 or 1) end
        if mf.Update then mf:Update() end
        local base = perChar and (MAX_ACCOUNT_MACROS or 120) or 0
        if mf.SelectMacro then mf:SelectMacro(index - base, true) end
    end)
end

-- Returns the new macro's index, or nil and why.
local function Create(spell, body, perChar, pickup)
    if not spell then return nil, "Pick a spell first." end
    if InCombatLockdown() then return nil, "Macros can't be made in combat. Try again after the fight." end
    if not body or body:gsub("%s", "") == "" then return nil, "The macro is empty." end
    local room, max = MacroRoom(perChar)
    if not room then
        return nil, (perChar and "Your character macros are full (" or "Your general macros are full (") .. max .. "). Delete one first."
    end
    -- keep unsaved edits in Blizzard's window (its New button does the same)
    local mf = _G.MacroFrame
    if mf and mf.SaveMacro then pcall(mf.SaveMacro, mf) end
    local ok, index = pcall(CreateMacro, MacroName(spell.name), QUESTION_ICON, body:sub(1, BODY_MAX), perChar and true or nil)
    if not ok or not index then return nil, "The game didn't make the macro." end
    ShowInMacroWindow(index, perChar)
    if pickup and PickupMacro then pcall(PickupMacro, index) end
    return index
end

-- ==========================================
-- THE PANEL
-- ==========================================
local ROWS, ROW_H = 5, 22
local function Fill(parent, layer, r, g, b, a)
    local t = parent:CreateTexture(nil, layer)
    t:SetColorTexture(r, g, b, a)
    return t
end
local function Font(parent, obj)
    return parent:CreateFontString(nil, "OVERLAY", obj)
end
local function Choose(b, on)       -- a choice: lit, its lettering glowing, when chosen (the Hub's way)
    if AetherHub_ChoiceGlow then AetherHub_ChoiceGlow(b, on, true); return end
    b:SetNormalFontObject("AetherFontNormalSmall"); b:SetHighlightFontObject("AetherFontNormalSmall")
    if b.LockHighlight then if on then b:LockHighlight() else b:UnlockHighlight() end end
end

local function BuildPicker(mf)
    local f = CreateFrame("Frame", "AetherMacrosPicker", mf, "BackdropTemplate")
    f:SetSize(250, mf:GetHeight() > 0 and mf:GetHeight() or 424)
    f:SetPoint("TOPLEFT", mf, "TOPRIGHT", 8, 0)
    f:EnableMouse(true)
    f:Hide()
    if f.SetBackdrop then
        f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        f:SetBackdropColor(0.04, 0.055, 0.1, 0.96)
        f:SetBackdropBorderColor(BLUE[1], BLUE[2], BLUE[3], 0.8)
    end
    AetherDecorate(f, 28)
    if AetherHub_ReadingPane then AetherHub_ReadingPane(f) end   -- text on a soft-edged pane, the mist around it (Dec 15)
    local title = Font(f, "AetherFontNormal"); title:SetPoint("TOP", 0, -8); title:SetText("New From Spell")
    local close = AetherCloseButton(f)   -- the one Aether close button (Dec 15)

    f.spells, f.filtered, f.offset, f.recipe = {}, {}, 0, "plain"

    -- search
    local okS, search = pcall(CreateFrame, "EditBox", "AetherMacrosSearch", f, "SearchBoxTemplate")
    if not okS then search = CreateFrame("EditBox", "AetherMacrosSearch", f, "InputBoxTemplate") end
    search:SetSize(222, 20); search:SetPoint("TOPLEFT", 18, -38); search:SetAutoFocus(false)
    if type(search.Instructions) == "table" then search.Instructions:SetText("Search your spells") end
    f.search = search

    -- spell list
    local list = CreateFrame("Frame", nil, f)
    list:SetPoint("TOPLEFT", 12, -64); list:SetSize(226, ROWS * ROW_H)
    list:EnableMouseWheel(true)
    local track = Fill(list, "BACKGROUND", 0.12, 0.16, 0.25, 1)
    track:SetPoint("TOPRIGHT", 0, 0); track:SetSize(3, ROWS * ROW_H)
    local thumb = Fill(list, "ARTWORK", BLUE[1], BLUE[2], BLUE[3], 1)
    thumb:SetWidth(3)
    f.rows = {}
    for i = 1, ROWS do
        local r = CreateFrame("Button", nil, list, "BackdropTemplate")
        r:SetSize(218, ROW_H - 2); r:SetPoint("TOPLEFT", 0, -(i - 1) * ROW_H)
        if r.SetBackdrop then
            r:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
            r:SetBackdropColor(0.05, 0.07, 0.12, 0.95); r:SetBackdropBorderColor(0.15, 0.2, 0.32, 1)
        end
        if AetherHub_Round then AetherHub_Round(r, 5) end   -- the Aether rounded box (Release C)
        local hl = Fill(r, "HIGHLIGHT", BLUE[1], BLUE[2], BLUE[3], 0.18); hl:SetAllPoints()
        r.icon = r:CreateTexture(nil, "ARTWORK"); r.icon:SetSize(16, 16); r.icon:SetPoint("LEFT", 3, 0)
        r.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
        r.name = Font(r, "AetherFontHighlightSmall"); r.name:SetPoint("LEFT", r.icon, "RIGHT", 6, 0)
        r.name:SetPoint("RIGHT", -52, 0); r.name:SetJustifyH("LEFT"); r.name:SetWordWrap(false)
        r.rank = Font(r, "AetherFontDisableSmall"); r.rank:SetPoint("RIGHT", -5, 0)
        r:SetScript("OnClick", function(self) if self.spell then f:Select(self.spell) end end)
        f.rows[i] = r
    end
    local empty = Font(list, "AetherFontDisableSmall"); empty:SetPoint("CENTER"); f.empty = empty

    function f:Visible()
        return self.filtered[self.offset + 1] and math.min(ROWS, #self.filtered - self.offset) or 0
    end
    function f:DrawList()
        local maxOff = math.max(0, #self.filtered - ROWS)
        self.offset = math.max(0, math.min(self.offset, maxOff))
        for i, r in ipairs(self.rows) do
            local s = self.filtered[self.offset + i]
            r.spell = s
            r:SetShown(s ~= nil)
            if s then
                local sel = s == self.spell
                r.icon:SetTexture(s.icon or QUESTION_ICON)
                r.name:SetText(s.name)
                r.name:SetFontObject(sel and "AetherFontNormalSmall" or "AetherFontHighlightSmall")
                r.rank:SetText(s.rank or "")
                if r.SetBackdropColor then
                    r:SetBackdropColor(sel and 0.07 or 0.05, sel and 0.17 or 0.07, sel and 0.32 or 0.12, 0.95)
                    if sel then r:SetBackdropBorderColor(GOLD[1], GOLD[2], GOLD[3], 1)
                    else r:SetBackdropBorderColor(0.15, 0.2, 0.32, 1) end
                end
            end
        end
        empty:SetText(#self.spells == 0 and "No spells found" or (#self.filtered == 0 and "Nothing matches" or ""))
        local h = ROWS * ROW_H
        thumb:SetShown(#self.filtered > ROWS)
        if #self.filtered > ROWS then
            local th = math.max(12, h * ROWS / #self.filtered)
            thumb:SetHeight(th)
            thumb:ClearAllPoints()
            thumb:SetPoint("TOPRIGHT", list, "TOPRIGHT", 0, -(h - th) * self.offset / maxOff)
        end
    end
    function f:Filter()
        local q = (self.search:GetText() or ""):lower()
        self.filtered = {}
        for _, s in ipairs(self.spells) do
            if q == "" or s.name:lower():find(q, 1, true) then self.filtered[#self.filtered + 1] = s end
        end
        self.offset = 0
        self:DrawList()
    end
    list:SetScript("OnMouseWheel", function(_, d) f.offset = f.offset - d; f:DrawList() end)
    search:HookScript("OnTextChanged", function() f:Filter() end)
    search:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)

    -- recipes
    local rl = Font(f, "AetherFontHighlight"); rl:SetPoint("TOPLEFT", 16, -182); rl:SetText("Recipe")
    f.radios = {}
    for i = 1, RECIPE_ROWS do
        local b = CreateFrame("Button", nil, f)
        b:SetSize(222, 16)
        b.ring = b:CreateTexture(nil, "ARTWORK"); b.ring:SetTexture(MEDIA .. "ring_thin")
        b.ring:SetSize(13, 13); b.ring:SetPoint("LEFT", 0, 0)
        b.dot = b:CreateTexture(nil, "OVERLAY"); b.dot:SetTexture(MEDIA .. "disc_plain")
        b.dot:SetSize(6, 6); b.dot:SetPoint("CENTER", b.ring, "CENTER")
        b.dot:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1)
        b.text = Font(b, "AetherFontHighlightSmall"); b.text:SetPoint("LEFT", b.ring, "RIGHT", 6, 0)
        b.hint = Font(b, "AetherFontDisableSmall"); b.hint:SetPoint("RIGHT", 0, 0)
        -- the hint never runs over the label: it gets what's left, cut with "..."
        b.hint:SetPoint("LEFT", b.text, "RIGHT", 8, 0); b.hint:SetJustifyH("RIGHT")
        if b.hint.SetWordWrap then b.hint:SetWordWrap(false) end
        b:SetScript("OnEnter", function(self)
            local r = self.recipe
            local tip = r and r.tip
            if type(tip) == "function" then tip = tip(f.spell) end
            if not tip then return end
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:AddLine(r.label, 1, 0.69, 0)
            GameTooltip:AddLine(tip, 1, 1, 1, true)
            GameTooltip:Show()
        end)
        b:SetScript("OnLeave", function() GameTooltip:Hide() end)
        b:SetScript("OnClick", function(self)
            if self.recipe and self.usable then f.recipe = self.recipe.key; f:Compose() end
        end)
        f.radios[i] = b
    end
    -- the opener buttons (design A, Dec 10): under the opener recipe while it's chosen
    local ob = CreateFrame("Frame", nil, f)
    ob:SetSize(208, 10)
    ob.sub = Font(ob, "AetherFontDisableSmall"); ob.sub:SetPoint("TOPLEFT", 0, 0)
    ob.line = Fill(ob, "ARTWORK", 0.2, 0.32, 0.52, 1); ob.line:SetWidth(1)
    ob.line:SetPoint("TOPLEFT", -11, -16); ob.line:SetPoint("BOTTOMLEFT", -11, 0)
    ob.label = Font(ob, "AetherFontHighlightSmall"); ob.label:SetPoint("TOPLEFT", 0, -18); ob.label:SetText("Opener:")
    ob.chips = {}
    f.openerBox = ob

    function f:Layout()
        local y = -198
        local open = self.recipe == "opener" and self.spell and self:CurrentRecipe().key == "opener"
        local ops = open and OpenersFor(self.spell) or {}
        for _, b in ipairs(self.radios) do
            b:ClearAllPoints(); b:SetPoint("TOPLEFT", 16, y)
            if b:IsShown() then
                y = y - 17
                if b.recipe and b.recipe.key == "opener" and open then
                    ob:ClearAllPoints(); ob:SetPoint("TOPLEFT", 35, y)
                    ob.sub:SetText(b.recipe.sub)
                    local rows = math.ceil(#ops / 2)
                    for i, name in ipairs(ops) do
                        local c = ob.chips[i]
                        if not c then
                            c = AetherButton(ob, nil, true); c:SetSize(102, 18)
                            c:SetScript("OnClick", function(cb) f.opener = cb.value; f:Compose() end)
                            ob.chips[i] = c
                        end
                        c:ClearAllPoints()
                        c:SetPoint("TOPLEFT", ((i - 1) % 2) * 106, -34 - math.floor((i - 1) / 2) * 21)
                        c.value = name; c:SetText(name)
                        local fs = c.GetFontString and c:GetFontString()
                        if fs and fs.SetWidth then fs:SetWidth(96); if fs.SetWordWrap then fs:SetWordWrap(false) end end
                        Choose(c, name == f.opener)
                        c:Show()
                    end
                    for i = #ops + 1, #ob.chips do ob.chips[i]:Hide() end
                    local h = 34 + rows * 21 + 4
                    ob:SetHeight(h); ob:Show()
                    y = y - h
                end
            end
        end
        if not open then ob:Hide() end
        y = y - 10
        self.box:ClearAllPoints(); self.box:SetPoint("TOPLEFT", 12, y)
        y = y - 62 - 10
        self.saveL:ClearAllPoints(); self.saveL:SetPoint("TOPLEFT", 16, y - 4)
        for i, b in ipairs(self.saveButtons) do b:ClearAllPoints(); b:SetPoint("TOPLEFT", 66 + (i - 1) * 88, y) end
        local need = -y + 18 + 42
        local base = self.baseH or self:GetHeight()
        self.baseH = base
        self:SetHeight(math.max(base, need))
    end

    -- preview (editable)
    local box = CreateFrame("Frame", nil, f, "BackdropTemplate")
    box:SetPoint("TOPLEFT", 12, -304); box:SetSize(226, 62)
    f.box = box
    if box.SetBackdrop then
        box:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        box:SetBackdropColor(0.02, 0.03, 0.06, 1)
        box:SetBackdropBorderColor(0.5, 0.4, 0.15, 1)
    end
    if AetherHub_Round then AetherHub_Round(box, 5) end
    local sf = CreateFrame("ScrollFrame", nil, box)
    sf:SetPoint("TOPLEFT", 6, -5); sf:SetPoint("BOTTOMRIGHT", -6, 14)
    local edit = CreateFrame("EditBox", "AetherMacrosPreview", sf)
    edit:SetMultiLine(true); edit:SetAutoFocus(false); edit:SetMaxLetters(BODY_MAX)
    edit:SetFontObject("AetherFontHighlightSmall"); edit:SetWidth(212)
    sf:SetScrollChild(edit)
    sf:EnableMouseWheel(true)
    sf:SetScript("OnMouseWheel", function(self, d)
        local maxS = math.max(0, edit:GetHeight() - self:GetHeight())
        self:SetVerticalScroll(math.max(0, math.min(maxS, self:GetVerticalScroll() - d * 12)))
    end)
    box:SetScript("OnMouseDown", function() edit:SetFocus() end)
    edit:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)
    local count = Font(box, "AetherFontDisableSmall"); count:SetPoint("BOTTOMRIGHT", -6, 3)
    edit:SetScript("OnTextChanged", function(self)
        count:SetText(#(self:GetText() or "") .. "/" .. BODY_MAX)
    end)
    f.edit, f.count = edit, count

    -- general / character
    local saveL = Font(f, "AetherFontHighlightSmall"); saveL:SetPoint("TOPLEFT", 16, -376); saveL:SetText("Save as")
    f.saveL = saveL
    f.saveButtons = {}
    for i, opt in ipairs({ { "general", "General" }, { "character", "Character" } }) do
        local b = AetherButton(f, nil, true); b:SetSize(82, 18)
        b:SetPoint("TOPLEFT", 66 + (i - 1) * 88, -372); b:SetText(opt[2]); b.value = opt[1]
        b:SetScript("OnClick", function() db.saveTo = opt[1]; f:DrawSave() end)
        f.saveButtons[i] = b
    end
    function f:DrawSave()
        for _, b in ipairs(self.saveButtons) do Choose(b, b.value == db.saveTo) end
    end

    -- create
    local create = AetherButton(f); create:SetSize(108, 22); create:SetPoint("BOTTOMLEFT", 12, 10); create:SetText("Create")
    local createUp = AetherButton(f); createUp:SetSize(118, 22); createUp:SetPoint("BOTTOMRIGHT", -12, 10); createUp:SetText("Create + Pick Up")
    local function Go(pickup)
        local index, why = Create(f.spell, f.edit:GetText(), db.saveTo == "character", pickup)
        if not index then Say(why); return end
        f:Hide()
    end
    create:SetScript("OnClick", function() Go(false) end)
    createUp:SetScript("OnClick", function() Go(true) end)
    f.create, f.createUp = create, createUp
    function f:DrawCombat()
        local can = not InCombatLockdown() and self.spell ~= nil
        self.create:SetEnabled(can); self.createUp:SetEnabled(can)
    end

    -- choosing
    function f:Compose()
        local s = self.spell
        for _, b in ipairs(self.radios) do
            local r = b.recipe
            b:SetShown(r ~= nil)
            if r then
                b.usable = s == nil or r.ok(s)
                local on = b.usable and r.key == self.recipe and s ~= nil
                local hint = r.hint
                if type(hint) == "function" then hint = hint(s) end
                b.text:SetText(r.label); b.hint:SetText(hint or "")
                b.text:SetFontObject(b.usable and "AetherFontHighlightSmall" or "AetherFontDisableSmall")
                local c = on and GOLD or (b.usable and BLUE or GRAY)
                b.ring:SetVertexColor(c[1], c[2], c[3], 1)
                b.dot:SetShown(on)
            end
        end
        -- the opener you picked stays picked while it fits this spell
        local ops = s and OpenersFor(s) or {}
        local keep = false
        for _, n in ipairs(ops) do if n == self.opener then keep = true end end
        if not keep then self.opener = ops[1] end
        if s then self.edit:SetText(Body(self:CurrentRecipe(), s, db.tooltip, self.opener)) else self.edit:SetText("") end
        self:Layout()
        self:DrawCombat()
    end
    function f:CurrentRecipe()
        for _, r in ipairs(self.recipes) do
            if r.key == self.recipe and r.ok(self.spell) then return r end
        end
        return RECIPES[1]
    end
    function f:Select(s)
        self.spell = s
        if not self:CurrentRecipe() or self:CurrentRecipe().key ~= self.recipe then self.recipe = "plain" end
        self:DrawList(); self:Compose()
    end
    function f:Refresh()
        local spells, byName = Spells()
        self.spells = spells
        self.recipes = ClassRecipes(Context(byName))
        for i, b in ipairs(self.radios) do b.recipe = self.recipes[i] end
        if self.spell then self.spell = byName[self.spell.name] end
        self:Filter(); self:Compose(); self:DrawSave()
    end
    f:SetScript("OnShow", function(self) self:Refresh() end)
    f:RegisterEvent("PLAYER_REGEN_DISABLED"); f:RegisterEvent("PLAYER_REGEN_ENABLED"); f:RegisterEvent("SPELLS_CHANGED")
    f:SetScript("OnEvent", function(self, event)
        if not self:IsShown() then return end
        if event == "SPELLS_CHANGED" then self:Refresh() else self:DrawCombat() end
    end)
    return f
end

-- ==========================================
-- THE BUTTON IN BLIZZARD'S MACRO WINDOW
-- ==========================================
local button
local function Setup()
    local mf = _G.MacroFrame
    if button or not mf then return end
    button = AetherButton(mf, "AetherMacrosFromSpell")
    button:SetSize(84, 22)
    -- the empty spot between Delete (left) and New (right) in the bottom row
    button:SetPoint("BOTTOMLEFT", mf, "BOTTOMLEFT", 88, 4)
    button:SetText("From Spell...")
    local fs = button.GetFontString and button:GetFontString()
    if fs and fs.GetStringWidth and fs:GetStringWidth() > 76 then
        button:SetNormalFontObject("AetherFontNormalSmall"); button:SetHighlightFontObject("AetherFontNormalSmall")
    end
    button:SetScript("OnClick", function()
        picker = picker or BuildPicker(mf)
        picker:SetShown(not picker:IsShown())
    end)
    button:SetShown(db.enabled)
end

local function Apply()
    if button then button:SetShown(db.enabled) end
    if picker and not db.enabled then picker:Hide() end
    if picker and picker:IsShown() then picker:Compose(); picker:DrawSave() end
end

-- ==========================================
-- SLASH COMMANDS (the Hub uses these too)
-- ==========================================
SLASH_AETHERMACROS1, SLASH_AETHERMACROS2 = "/amacros", "/aethermacros"
SlashCmdList.AETHERMACROS = function(input)
    local cmd, val = strsplit(" ", strlower(strtrim(input or "")), 2)
    if cmd == "on" or cmd == "off" then
        db.enabled = cmd == "on"
        Say("From Spell button " .. (db.enabled and "on." or "off."))
    elseif cmd == "general" or cmd == "character" then
        db.saveTo = cmd
        Say("New macros are saved as " .. cmd .. " macros.")
    elseif cmd == "tooltip" and (val == "on" or val == "off") then
        db.tooltip = val == "on"
        Say("#showtooltip line " .. (db.tooltip and "on." or "off."))
    elseif cmd == "defaults" then
        for k, v in pairs(DEFAULTS) do db[k] = v end
        Say("Back to the default settings.")
    elseif cmd == "show" or cmd == "" then
        if InCombatLockdown() then Say("Open it after the fight."); return end
        if not _G.MacroFrame and C_AddOns and C_AddOns.LoadAddOn then pcall(C_AddOns.LoadAddOn, "Blizzard_MacroUI") end
        if ShowMacroFrame then pcall(ShowMacroFrame) elseif _G.MacroFrame then ShowUIPanel(_G.MacroFrame) end
        Setup()
        if button and db.enabled then
            picker = picker or BuildPicker(_G.MacroFrame)
            picker:Show()
        end
        return
    else
        Say("/amacros on | off | general | character | tooltip on|off | defaults | show")
        return
    end
    Apply()
end

-- ==========================================
-- EVENTS
-- ==========================================
local ev = CreateFrame("Frame")
ev:RegisterEvent("ADDON_LOADED")
ev:RegisterEvent("PLAYER_LOGIN")
ev:SetScript("OnEvent", function(_, event, arg1)
    if event == "ADDON_LOADED" and arg1 == ADDON then
        if type(AetherMacrosDB) ~= "table" then
            local fresh = AetherHub_Defaults and AetherHub_Defaults.data and AetherHub_Defaults.data[ADDON]
            AetherMacrosDB = {}
            for k, v in pairs(fresh or {}) do AetherMacrosDB[k] = v end
        end
        db = AetherMacrosDB
        for k, v in pairs(DEFAULTS) do if db[k] == nil then db[k] = v end end
    elseif event == "ADDON_LOADED" and arg1 == "Blizzard_MacroUI" then
        Setup()
    elseif event == "PLAYER_LOGIN" then
        Setup()      -- if the macro window is already loaded
    end
end)

-- for tests
AetherMacros_Internal = { Spells = Spells, RECIPES = RECIPES, ClassRecipes = ClassRecipes, Context = Context,
    OpenersFor = OpenersFor,
    Body = Body, MacroName = MacroName, Create = Create, Setup = Setup, DB = function() return db end,
    Picker = function() return picker end }
