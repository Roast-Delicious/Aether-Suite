# AetherMacros 1.0.0 (Dec 7): "From Spell..." in the macro window; spells
# from the spellbook (highest rank per name, no passives), class recipes,
# the macro text, the name cut to 16, CreateMacro general/character, the
# limits, combat, and picking it up.
src = open('frames_test.py').read()
pre = src.split("src=open('/home/claude/brand/AetherFrames")[0]
exec(pre)
L.execute(r'''
local M = getmetatable(UIParent)
function M.GetText(s) return s.text end
function M.SetEnabled(s, v) s.enabled = v and true or false end
function M.GetFontString(s) return s.fs end
function M.GetHeight(s) return s.h end
CLASS = "HUNTER"
UnitClass = function() return "Hunter", CLASS, 3 end
HasPetUI = function() return false end
COMBAT = false; InCombatLockdown = function() return COMBAT end
Enum = { SpellBookSpellBank = { Player = 0 }, SpellBookItemType = { Spell = 1, FutureSpell = 2 } }
BOOK = {
  { 1, 75, "Auto Shot", 132369, false, "" },
  { 1, 19434, "Aimed Shot", 135130, false, "Rank 1" },
  { 1, 20900, "Aimed Shot", 135130, false, "Rank 2" },
  { 1, 1978, "Serpent Sting", 132204, false, "Rank 2" },
  { 1, 13163, "Aspect of the Monkey", 132159, false, "" },
  { 1, 9999, "Some Passive", 1, true, "Passive" },
  { 2, 1494, "Track Beasts", 1, false, "" },
  { 1, 8888, "Future Shot", 1, false, "Rank 1" },
}
FUTURE = { [8888] = true }
CAST = { [19434] = 3000, [20900] = 3000 }
HARM = { [75] = true, [19434] = true, [20900] = true, [1978] = true }
HELP = { [13163] = true }
C_SpellBook = {
  GetNumSpellBookSkillLines = function() return 1 end,
  GetSpellBookSkillLineInfo = function() return { itemIndexOffset = 0, numSpellBookItems = #BOOK } end,
  GetSpellBookItemInfo = function(i) local b = BOOK[i]; if not b then return nil end
    return { itemType = FUTURE[b[2]] and 2 or 1, spellID = b[2], name = b[3], iconID = b[4], isPassive = b[5] } end,
}
SUB = {}; for _, b in ipairs(BOOK) do SUB[b[2]] = b[6] end
C_Spell = {
  GetSpellSubtext = function(id) return SUB[id] end,
  GetSpellInfo = function(id) return { castTime = CAST[id] or 0 } end,
  IsSpellHarmful = function(id) return HARM[id] or false end,
  IsSpellHelpful = function(id) return HELP[id] or false end,
}
MACROS = { general = 0, char = 0 }; MADE = {}
GetNumMacros = function() return MACROS.general, MACROS.char end
CreateMacro = function(name, icon, body, perChar)
  MADE[#MADE + 1] = { name = name, icon = icon, body = body, perChar = perChar }
  if perChar then MACROS.char = MACROS.char + 1; return 120 + MACROS.char end
  MACROS.general = MACROS.general + 1; return MACROS.general
end
PICKED = nil; PickupMacro = function(i) PICKED = i end
SAID = {}; print = function(m) SAID[#SAID + 1] = m end
MacroFrame = CreateFrame("Frame", "MacroFrame", UIParent); MacroFrame:SetSize(338, 424); MacroFrame.shown = true
MacroFrame.ChangeTab = function(self, t) self.tab = t end
MacroFrame.SelectMacro = function(self, i) self.selected = i end
MacroFrame.SaveMacro = function(self) self.saved = (self.saved or 0) + 1 end
''')
src = open('/home/claude/brand/AetherMacros/AetherMacros.lua').read().replace("local ADDON = ...", "local ADDON = 'AetherMacros'")
L.execute(src)
L.execute('''
for _, o in ipairs(ALL) do if o.scripts.OnEvent and not o.name then EV = o end end
EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherMacros")
EV.scripts.OnEvent(EV, "ADDON_LOADED", "Blizzard_MacroUI")
I = AetherMacros_Internal
''')
bad = 0
def check(c, m):
    global bad
    print(("ok   " if c else "FAIL ") + m); bad += 0 if c else 1
E = L.eval
B = 'AetherMacrosFromSpell'
check(E(B + ' ~= nil') and E(B + '.parent == MacroFrame'), "From Spell button in the macro window")
pt = E(B + '.pts[1]')
check(pt and pt[1] == "BOTTOMLEFT" and pt[4] == 88 and pt[5] == 4 and E(B + '.w') == 84, "in the gap between Delete (4..84) and New (176..256)")
L.execute('SP, BY = I.Spells()')
names = [E('SP[%d].name' % i) for i in range(1, E('#SP') + 1)]
check(names == ["Aimed Shot", "Aspect of the Monkey", "Auto Shot", "Serpent Sting", "Track Beasts"], "spells: sorted, one per name, no passives or unlearned (%s)" % names)
check(E('BY["Aimed Shot"].id') == 20900 and E('BY["Aimed Shot"].rank') == "Rank 2", "Aimed Shot: its highest rank")
L.execute('CTX = I.Context(BY); CR = I.ClassRecipes(CTX)')
keys = [E('CR[%d].key' % i) for i in range(1, E('#CR') + 1)]
check(keys == ["plain", "stop", "autoshot", "mouseover", "pet", "self"], "hunter recipes: Auto Shot, pet, no wand (%s)" % keys)
def body(key, spell, tip=True):
    return E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "%s" then return I.Body(r, BY["%s"], %s) end end end)()' % (key, spell, 'true' if tip else 'false'))
check(body("plain", "Aimed Shot") == "#showtooltip\n/cast Aimed Shot", "plain: no rank, so always the highest")
check(body("plain", "Aimed Shot", False) == "/cast Aimed Shot", "without the #showtooltip line")
check(body("plain", "Auto Shot") == "#showtooltip\n/cast !Auto Shot", "Auto Shot itself: never toggles off")
check(body("autoshot", "Aimed Shot") == "#showtooltip\n/cast Aimed Shot\n/cast !Auto Shot", "keep Auto Shot on (the user's own Aimed Shot macro)")
check(body("mouseover", "Serpent Sting") == "#showtooltip\n/cast [@mouseover,harm,nodead][] Serpent Sting", "mouseover, harmful")
check(body("self", "Aspect of the Monkey") == "#showtooltip\n/cast [mod:alt,@player][] Aspect of the Monkey", "Alt = self")
check(body("pet", "Serpent Sting") == "#showtooltip\n/petattack [harm,nodead]\n/cast Serpent Sting", "send pet")
ok = lambda key, spell: E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "%s" then return r.ok(BY["%s"]) and true or false end end end)()' % (key, spell))
check(ok("stop", "Aimed Shot") and ok("stop", "Serpent Sting") and not ok("stop", "Auto Shot"), "stop first: cast-time spells too (Dec 8), not Auto Shot")
check(not ok("autoshot", "Auto Shot") and not ok("autoshot", "Aspect of the Monkey"), "keep Auto Shot: not on itself or helpful spells")
check(not ok("self", "Serpent Sting") and not ok("pet", "Aspect of the Monkey"), "self only helpful, pet only harmful")
# a warlock: wand, pet; no Auto Shot
L.execute('CLASS = "WARLOCK"; BW = { ["Shoot"] = {}, ["Shadow Bolt"] = {} }; CRW = I.ClassRecipes(I.Context(BW))')
kw = [E('CRW[%d].key' % i) for i in range(1, E('#CRW') + 1)]
check(kw == ["plain", "stop", "wand", "mouseover", "pet", "self"], "warlock recipes: wand, pet (%s)" % kw)
# Dec 8: channels (no cast time reported) aren't instant: Drain Soul gets no
# "Then keep wanding" (it would cut the channel), and its stop-first warns
L.execute('DS = { name = "Drain Soul", castTime = 0, harmful = true }; CO = { name = "Corruption", castTime = 0, harmful = true }')
rk = lambda key, sp: E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "%s" then return r.ok(%s) and true or false end end end)()' % (key, sp))
check(not rk("wand", "DS") and rk("wand", "CO"), "Drain Soul: no keep-wanding (Corruption still has it)")
check(rk("stop", "DS"), "Drain Soul: stop current cast first is offered")
sb = E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "stop" then return I.Body(r, DS, true) end end end)()')
check(sb == "#showtooltip\n/stopattack\n/stopcasting\n/cast Drain Soul", "warlock (wand): stop first stops the wand too (Dec 8 05:57): %r" % sb)
hint = lambda sp: E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "stop" then return r.hint(%s) end end end)()' % sp)
check(hint("DS") == "press once" and hint("CO") == "stops your wand", "hints: short (%s / %s)" % (hint("DS"), hint("CO")))
tip = lambda sp: E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "stop" then return r.tip(%s) end end end)()' % sp)
check("cuts the channel" in tip("DS"), "Drain Soul's tooltip: a second press cuts the channel")
L.execute('CLASS = "PRIEST"; CRP = I.ClassRecipes(I.Context(BW))')
kp = [E('CRP[%d].key' % i) for i in range(1, E('#CRP') + 1)]
check(kp == ["plain", "stop", "wand", "mouseover", "self"], "priest: no pet (%s)" % kp)
# Dec 10: opener first on each target (the Hunter's Mark trick, for a warlock's curse)
L.execute('''CLASS = "WARLOCK"
BO = { ["Shoot"] = {}, ["Corruption"] = { name = "Corruption", castTime = 0, harmful = true },
       ["Curse of the Elements"] = { name = "Curse of the Elements", castTime = 0, harmful = true },
       ["Curse of Agony"] = { name = "Curse of Agony", castTime = 0, harmful = true },
       ["Life Tap"] = { name = "Life Tap", castTime = 0, helpful = true } }
CRO = I.ClassRecipes(I.Context(BO))''')
ko = [E('CRO[%d].key' % i) for i in range(1, E('#CRO') + 1)]
check(ko[:2] == ["plain", "opener"] and len(ko) == 7, "warlock with curses: the opener recipe, second (%s)" % ko)
ob = lambda sp, op: E('(function() for _, r in ipairs(I.RECIPES) do if r.key == "opener" then return I.Body(r, BO["%s"], true, %s) end end end)()' % (sp, op))
check(ob("Corruption", '"Curse of the Elements"') == "#showtooltip Corruption\n/castsequence reset=target Curse of the Elements, null\n/cast Corruption",
      "opener macro: curse once per target, then Corruption; shows Corruption's icon")
check(ob("Corruption", '"Curse of Agony"').endswith("Curse of Agony, null\n/cast Corruption"), "the picked opener goes in")
ops = lambda sp: [E('I.OpenersFor(BO["%s"])[%d]' % (sp, i)) for i in range(1, E('#I.OpenersFor(BO["%s"])' % sp) + 1)]
check(ops("Corruption") == ["Curse of the Elements", "Curse of Agony"], "openers: the ones you know, in order (%s)" % ops("Corruption"))
check(ops("Curse of Agony") == ["Curse of the Elements"], "a spell isn't its own opener")
check(not rk("opener", 'BO["Life Tap"]'), "not for helpful spells")
L.execute('CLASS = "PRIEST"; CRN = I.ClassRecipes(I.Context(BW))')
check("opener" not in [E('CRN[%d].key' % i) for i in range(1, E('#CRN') + 1)], "no opener recipe without a known opener")
L.execute('CLASS = "HUNTER"')
check(E('I.MacroName("Aspect of the Monkey")') == "Aspect of the Mo", "name cut to 16")
check(E('#I.MacroName("Ééééééééé")') <= 16 and E('I.MacroName("Ééééééééé")') == "Éééééééé", "cut on a whole character")
# the panel
L.execute('AetherMacrosFromSpell.scripts.OnClick(AetherMacrosFromSpell); P = I.Picker(); P.scripts.OnShow(P)')
check(E('P.shown') and E('P.parent == MacroFrame') and E('P.pts[1][3]') == "TOPRIGHT", "panel docked to the macro window's right")
check(E('P.create.enabled') == False, "Create waits for a spell")
L.execute('P:Select(BY and P.shown and (function() for _, s in ipairs(P.spells) do if s.name == "Aimed Shot" then return s end end end)())')
check(E('P.edit.text') == "#showtooltip\n/cast Aimed Shot", "pick Aimed Shot: plain preview")
check(E('P.radios[2].usable') == True and E('P.radios[3].usable') == True, "stop first usable on a cast-time spell (Dec 8), keep Auto Shot usable")
check(E('P.radios[2].hint.text') == "press once", "...with a short warning that fits (%s)" % E('P.radios[2].hint.text'))
L.execute('GameTooltip = GameTooltip or {}; TT = {}; GameTooltip.SetOwner = function() end; GameTooltip.Show = function() end; GameTooltip.AddLine = function(_, t) TT[#TT + 1] = t end; P.radios[2].scripts.OnEnter(P.radios[2])')
check(E('TT[2]') == "Stops your wand, then starts the cast. Press once: a second press restarts the cast.", "...the whole warning in its tooltip")
L.execute('P.radios[2].scripts.OnClick(P.radios[2])')
check(E('P.edit.text') == "#showtooltip\n/stopcasting\n/cast Aimed Shot", "stop first on a cast-time spell: /stopcasting then the cast")
L.execute('P.radios[3].scripts.OnClick(P.radios[3])')
check(E('P.edit.text') == "#showtooltip\n/cast Aimed Shot\n/cast !Auto Shot", "recipe changes the preview")
L.execute('P.edit.text = P.edit.text .. "\\n/say hi"; P.create.scripts.OnClick(P.create)')
check(E('#MADE') == 1 and E('MADE[1].body').endswith("/say hi") and E('MADE[1].perChar') is None and E('MADE[1].icon') == 134400, "Create: general macro with your edit, question-mark icon")
check(E('MacroFrame.tab') == 1 and E('MacroFrame.selected') == 1 and E('MacroFrame.saved') == 1 and not E('P.shown'), "shown in Blizzard's window, its edits saved first, panel closes")
L.execute('P:Show(); P.scripts.OnShow(P); P:Select(P.spells[4]); P.saveButtons[2].scripts.OnClick(P.saveButtons[2]); P.createUp.scripts.OnClick(P.createUp)')
check(E('MADE[2].perChar') == True and E('PICKED') == 121 and E('MacroFrame.tab') == 2 and E('MacroFrame.selected') == 1, "Create + Pick Up: character macro on your cursor")
check(E('I.DB().saveTo') == "character", "remembers General/Character")
L.execute('P:Show(); P:Select(P.spells[4]); COMBAT = true; P.create.scripts.OnClick(P.create)')
check(E('#MADE') == 2 and "combat" in E('SAID[#SAID]'), "in combat: nothing made, says why")
L.execute('COMBAT = false; MACROS.char = 18; P.create.scripts.OnClick(P.create)')
check(E('#MADE') == 2 and "full" in E('SAID[#SAID]'), "character macros full: says so")
L.execute('SlashCmdList.AETHERMACROS("off")')
check(E('AetherMacrosFromSpell.shown') == False and E('P.shown') == False, "/amacros off hides the button and panel")
L.execute('SlashCmdList.AETHERMACROS("on"); SlashCmdList.AETHERMACROS("tooltip off"); SlashCmdList.AETHERMACROS("general")')
check(E('AetherMacrosFromSpell.shown') and E('I.DB().tooltip') == False and E('I.DB().saveTo') == "general", "on, tooltip off, general")
L.execute('SlashCmdList.AETHERMACROS("defaults")')
check(E('I.DB().tooltip') == True and E('I.DB().enabled') == True, "defaults")
print("ALL OK" if not bad else "%d FAILED" % bad)
