# AetherMarks (user, Dec 25 19:24-20:00: Urs'anah, "a uniquely named quest
# mob", was blue): a 0/1 item that names its owner makes that mob purple, for
# mobs our one-of-a-kind list doesn't know. Up close (tooltip) and far (log).
src = open('marks_drops_test.py').read().split("-- two characters' saved lists")[0] + "''')\n"
exec(src)
L.execute("AetherMarksDB = { learned = { ['251115'] = { [\"Head of Urs'anah\"] = true }, [\"n:Urs'anah\"] = { [\"Head of Urs'anah\"] = true } } }; AetherMarksCharDB = { quest = true }")
for f in ('Drops', 'Unique'): L.execute(open('/home/claude/aether-suite/AetherMarks/AetherMarks_%s.lua' % f).read())
s = open('/home/claude/aether-suite/AetherMarks/AetherMarks.lua').read()
for f in ('NeedsForQuest', 'NeedsFromLog'): s = s.replace("local function %s(" % f, "function %s(" % f, 1)
L.execute(s, 'AetherMarks'); L.execute('EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherMarks")'); g = L.globals()
def log(*o):
    L.execute('OBJ = {%s}; EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE")' % ','.join('{text=[[%s]], type="%s", finished=false, numRequired=%d}' % x for x in o))
def far(name, key): r = g.NeedsFromLog(name, key); return bool(r[0]), bool(r[1])
def near(name, key, *lines):
    L.execute('C_TooltipInfo = { GetUnit = function() return { lines = { {leftText=[[%s]]}, %s } } end }' % (name, ','.join('{leftText=[[ - %s]]}' % x for x in lines))); r = g.NeedsForQuest('target', name, key); return bool(r[0]), bool(r[1])
log(("Head of Urs'anah: 0/1", "item", 1), ("Ursera Scavenger slain: 4/8", "monster", 8))
expect("Urs'anah, far: purple", far("Urs'anah", "251115"), (True, True))
expect("...with her ID hidden", far("Urs'anah", None), (True, True))
expect("Urs'anah, near: purple", near("Urs'anah", "251115", "Head of Urs'anah: 0/1"), (True, True))
expect("Ursera Scavenger: blue", far("Ursera Scavenger", "251114"), (True, False))
expect("a title: Nezzliok's Head from Nezzliok the Dire", near("Nezzliok the Dire", "999999", "Nezzliok's Head: 0/1"), (True, True))
expect("an ordinary mob's 0/1 item that isn't a name: blue", near("River Crocolisk", "999998", "Large River Crocolisk Skin: 0/1"), (True, False))
expect("...nor a longer name that ends the same", near("Anah", "999997", "Head of Urs'anah: 0/1"), (True, False))
expect("more than one wanted: blue", near("Laughing Sister", "4054", "Laughing Sister's Hair: 0/4"), (True, False))
expect("done: nothing", near("Urs'anah", "251115", "Head of Urs'anah: 1/1"), (False, False))
print("ALL OK" if ok else "FAILED"); import sys; sys.exit(0 if ok else 1)
