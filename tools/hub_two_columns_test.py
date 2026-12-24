# Two checkboxes on one row of a Hub page: the first label must end before the
# second box (user, Dec 23 18:10: "an extra checkmark button by the NPC
# options"). Column 2 starts at 210; the label starts 22 in, and the game
# draws our 12 px font 1.14 px per measured px (from that screenshot).
import re, sys
from PIL import ImageFont
H = '/home/claude/brand/AetherHub/'
f = ImageFont.truetype(H + 'Media/Fonts/FiraSans-Regular.ttf', 120)
s = open(H + 'AetherHub_Pages.lua').read()
calls = [m.start() for m in re.finditer(r'AddCheck\(p, ', s)] + [len(s)]
bad = n = 0; prev = None
for a, b in zip(calls, calls[1:]):
    blk = s[a:min(b, a + 600)]
    m = re.match(r'AddCheck\(p, "([^"]*)"', blk); label = m and m[1]
    if re.search(r',\s*210,\s*(nil|true|false),', blk) and prev:
        w = f.getlength(prev) / 10 * 1.14; n += 1
        good = 22 + w < 206; bad += not good
        print(('ok   ' if good else 'FAIL ') + '"%s" ends at %.0f, before "%s" at 210' % (prev, 22 + w, label))
    prev = label
print('ALL OK' if not bad and n else 'FAILED'); sys.exit(1 if bad or not n else 0)
