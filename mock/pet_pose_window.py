# A pet pose chooser (user Dec 16 07:10: "Would be cool to have a window where
# a pet class could choose a pet animation"; "Not sure how it will look with
# other pets"). Remembered per pet. Two layouts:
#   A  one big live preview with < > to step through, Use this / Usual
#   B  a grid of small live previews, one per animation; click one
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FD = '/home/claude/aether-suite/AetherHub/Media/Fonts/FiraSans-'
def F(w, s): return ImageFont.truetype(FD + w + '.ttf', s)
NAVY, LINE, BLUE = (11, 18, 32), (47, 111, 181), (77, 166, 255)
GOLD, SOFT, WHITE, GRAY = (255, 176, 0), (255, 214, 120), (235, 235, 235), (150, 156, 166)
shot = Image.open('/mnt/user-data/uploads/43308fbf-image.png').convert('RGB')
bird = shot.crop((805, 732, 1005, 932))                      # Johnson, in the world
def ring(img, cx, cy, r, src, glow=False, flip=False, rot=0, scale=1.0):
    d = ImageDraw.Draw(img)
    if glow:
        g = Image.new('L', img.size, 0); ImageDraw.Draw(g).ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=170)
        g = g.filter(ImageFilter.GaussianBlur(10))
        img.paste(Image.new('RGB', img.size, (255, 176, 0)), (0, 0), g)
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=(20, 32, 54), outline=(60, 120, 190), width=3)
    disc = Image.new('RGB', (2 * r, 2 * r), (70, 160, 240))
    dd = ImageDraw.Draw(disc)
    for k in range(r, 0, -1):
        t = k / r; c = (int(50 + 60 * (1 - t)), int(120 + 70 * (1 - t)), int(200 + 50 * (1 - t)))
        dd.ellipse((r - k, r - k, r + k, r + k), fill=c)
    b = src.transpose(Image.FLIP_LEFT_RIGHT) if flip else src
    b = b.rotate(rot, Image.BICUBIC, expand=False, fillcolor=(0, 0, 0))
    s = int(2 * r * 1.05 * scale)
    b = b.resize((s, s), Image.LANCZOS)
    # drop the snowy background: keep the bird's dark/brown pixels
    a = np.array(b).astype(int)
    m = ((a[..., 0] - a[..., 2] > 12) | (a.sum(-1) < 150)).astype(np.uint8) * 255
    mask = Image.fromarray(m).filter(ImageFilter.GaussianBlur(1))
    disc.paste(b, ((2 * r - s) // 2, (2 * r - s) // 2 + 6), mask)
    cm = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(cm).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    img.paste(disc, (cx - r, cy - r), cm)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD, width=2)
def button(d, x, y, w, text, h=34, size=18, on=False):
    d.rounded_rectangle((x, y, x + w, y + h), 4, fill=(60, 44, 8) if on else (18, 34, 62), outline=GOLD if on else BLUE, width=2)
    f = F('SemiBold', size); tw = d.textlength(text, font=f)
    d.text((x + (w - tw) / 2, y + (h - size) / 2 - 2), text, font=f, fill=(255, 226, 150) if on else GOLD)
def window(img, x0, y0, w, h, title):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 8, fill=NAVY, outline=LINE, width=2)
    d.rectangle((x0 + 2, y0 + 2, x0 + w - 2, y0 + 40), fill=(19, 40, 74))
    d.text((x0 + 16, y0 + 8), title, font=F('SemiBold', 22), fill=GOLD)
    d.text((x0 + w - 32, y0 + 6), "x", font=F('Bold', 24), fill=GOLD)
    return d
W, H = 1500, 700
img = Image.new('RGB', (W, H), (8, 12, 20))
d = ImageDraw.Draw(img)
d.text((20, 12), "A  One preview, step through", font=F('Bold', 28), fill=GOLD)
d.text((770, 12), "B  All of them at once, click one", font=F('Bold', 28), fill=GOLD)
# ---- A ----
d = window(img, 20, 60, 700, 610, "Johnson's portrait pose")
ring(img, 370, 290, 150, bird)
d = ImageDraw.Draw(img)
for x, t in ((95, "<"), (605, ">")):
    d.rounded_rectangle((x, 255, x + 50, 325), 6, fill=(18, 34, 62), outline=BLUE, width=2)
    d.text((x + 15, 266), t, font=F('Bold', 36), fill=GOLD)
d.text((370 - d.textlength("Walk", font=F('SemiBold', 26)) / 2, 470), "Walk", font=F('SemiBold', 26), fill=WHITE)
s2 = "animation 4  ·  3 of 20"
d.text((370 - d.textlength(s2, font=F('Regular', 18)) / 2, 504), s2, font=F('Regular', 18), fill=GRAY)
button(d, 120, 560, 180, "Use this", on=True)
button(d, 320, 560, 180, "Usual (moving)")
d.text((520, 566), "for Johnson", font=F('Regular', 17), fill=GRAY)
d.text((40, 625), "Hunters and warlocks: open it from the Hub, or with /af portraits pose.", font=F('Regular', 16), fill=GRAY)
# ---- B ----
d = window(img, 770, 60, 710, 610, "Johnson's portrait pose")
names = ["Usual", "Stand", "Walk", "Run", "Sit", "Sleep", "Roar", "Attack", "Dead"]
k = 0
for r in range(3):
    for c in range(3):
        cx, cy = 770 + 120 + c * 230, 60 + 130 + r * 165
        on = names[k] == "Walk"
        ring(img, cx, cy, 52, bird, glow=on, flip=(k % 2 == 1), rot=[0, 8, -6, 12, -10, 4, -14, 6, 90][k], scale=[1, .9, 1, 1.1, .85, .8, 1.05, 1.1, .9][k])
        d = ImageDraw.Draw(img)
        f = F('SemiBold', 18)
        d.text((cx - d.textlength(names[k], font=f) / 2, cy + 62), names[k], font=f, fill=SOFT if on else WHITE)
        k += 1
d.text((790, 628), "Each ring plays its animation live; the gold one is Johnson's.", font=F('Regular', 16), fill=GRAY)
img.save('/home/claude/mk/pet_pose_window.png'); print('ok')
