# The Character window's PvP side tab gets our glyph on both factions.
# Icon file IDs from /skins tree dumps: Horde 8197098 (Nov 25), Alliance 8197097 (Nov 27, Soup).
import re, sys
src = open('/home/claude/brand/AetherSkins/AetherSkins_Pass3.lua').read()
m = re.search(r'local TAB_BY_ICON = \{(.*?)\n\}', src, re.S)
ok = True
for fid, who in (("8197098", "Horde"), ("8197097", "Alliance")):
    hit = re.search(r'\["%s"\]\s*=\s*"tab_pvp"' % fid, m.group(1))
    print(("ok  " if hit else "FAIL") + " PvP tab glyph for %s icon %s" % (who, fid))
    ok = ok and bool(hit)
sys.exit(0 if ok else 1)
