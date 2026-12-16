# A Find button on the world map, beside NPCs (user Dec 16 06:14: "no button
# on the map, or something?"; Find an NPC was only in the NPCs menu).
from PIL import Image, ImageDraw, ImageFont
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(w, s): return ImageFont.truetype(FD + w + '.ttf', s)
GOLD, BLUE = (255, 176, 0), (77, 166, 255)
m = Image.open('/home/claude/aether-suite/refs/map_window_src.png').convert('RGB')
img = m.crop((0, 0, 1080, 420))
d = ImageDraw.Draw(img)
def btn(x, y, w, h, text, mag=False):
    d.rounded_rectangle((x, y, x + w, y + h), 5, fill=(14, 26, 48), outline=BLUE, width=2)
    f = F('SemiBold', 19); tw = d.textlength(text, font=f)
    tx = x + (w - tw) / 2 + (9 if mag else 0)
    if mag:                                   # a small magnifier before the word
        cx, cy = tx - 15, y + h / 2 - 1
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=GOLD, width=2)
        d.line((cx + 4, cy + 4, cx + 10, cy + 10), fill=GOLD, width=3)
    d.text((tx, y + (h - 19) / 2 - 3), text, font=f, fill=GOLD)
# the map area starts below the bar (~y 128); NPCs at its top-left
X, Y = 34, 140
btn(X, Y, 84, 30, "NPCs")
btn(X + 92, Y, 104, 30, "Find", mag=True)
# tooltip
tx, ty = X + 92, Y + 40
d.rounded_rectangle((tx, ty, tx + 380, ty + 96), 6, fill=(10, 16, 30), outline=(47, 111, 181), width=2)
d.text((tx + 14, ty + 10), "Find an NPC", font=F('SemiBold', 20), fill=(235, 235, 235))
d.text((tx + 14, ty + 40), "Search by name or job, nearest first,", font=F('Regular', 17), fill=(170, 175, 185))
d.text((tx + 14, ty + 64), "and get directions there.", font=F('Regular', 17), fill=(170, 175, 185))
img = img.resize((int(img.width * 1.25), int(img.height * 1.25)), Image.LANCZOS)
img.save('/home/claude/mk/npc_find_button.png')
print('ok')
