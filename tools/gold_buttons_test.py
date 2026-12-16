# Button lettering is Aether gold in every window (user Dec 15 16:59: "check all
# windows, hub included. text on buttons should be gold"), and the Hub's Reload
# button sits at the foot of the sidebar, with a stand-in during fights.
import re, glob
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
R = '/home/claude/brand/'
for p in sorted(glob.glob(R + 'Aether*/*.lua')):
    s = open(p).read()
    for m in re.finditer(r'local function AetherButton\(.*?\nend', s, re.S):
        body = m.group(0)
        check('AetherFontHighlight' not in body.split('SetDisabledFontObject')[0] and 'AetherFontNormal' in body,
              "%s: its buttons letter in gold" % p.split('/')[-1])
s = open(R + 'AetherSkins/AetherSkins_Windows.lua').read()
check('Make("AetherSkinsFontButton", "SemiBold", 12, GOLD)' in s, "Blizzard's buttons (AetherSkins) letter in gold")
s = open(R + 'AetherMacros/AetherMacros.lua').read()
check('"AetherFontHighlightSmall"); button:SetHighlightFontObject' not in s, "Macros' From Spell button stays gold when it shrinks its text")
h = open(R + 'AetherHub/AetherHub.lua').read()
check('AetherHub_ShowReload(hub, "BOTTOMLEFT", RX, RY)' in h and 'local RX, RY = 14, 12 + 22 + 8' in h, "the Reload button sits at the sidebar's foot, over Move Frames & Meter")
i = h.find('hub.reloadStandIn = stand')
check(i > 0 and 'stand:Disable()' in h[i - 1500:i] and 'stand:RegisterEvent("PLAYER_REGEN_DISABLED")' in h[i:i + 300], "a grayed stand-in shows during fights")
print("ALL OK" if ok else "FAILED")
