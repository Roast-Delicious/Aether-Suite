# Bobby (the Wisp) in the Legend's sample slots (user, Dec 8 16:07-16:09):
# smaller so he sits inside the frames with room, animated, and each one on
# its own timing (random bob phase and blink times) so they don't move in
# step. GIF at the user's screen size (mock/ref_legend.png) and 3x.
import math, random
from PIL import Image, ImageDraw, ImageFont
import logo_ideas as L, wisp_blink as W, wisp_final
M = '/home/claude/aether-suite/AetherHub/Media/'
shot = Image.open('/home/claude/aether-suite/mock/ref_legend.png').convert('RGBA')
N = L.N
FPS = 20
random.seed(7)
YS = [188, 251, 314, 377, 440, 503, 566]
# each slot: its own bob phase and its own blink times over the 6 s loop
SLOTS = [{'phase': random.random() * 2, 'blinks': sorted(random.uniform(0.3, 5.6) for _ in range(random.choice((1, 2))))} for _ in YS]
def bobby(t, s, size, tint=False):
    bob = 0.015 * math.sin(2 * math.pi * (t + s['phase']) / 2.0)
    open_, squash = 1.0, 0.0
    for b0 in s['blinks']:
        i = int((t - b0) * FPS)
        if 0 <= i < len(W.BLINK): open_ = W.BLINK[i]; squash = 0.06 * (1 - open_)
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = N / 2, N * 0.48 * 0.93
    sz = r * 0.78; pts = []
    for k in range(181):
        a = math.radians(k * 2)
        x = math.sin(a) * sz * 0.62 * (1 + squash * 0.5); y = -math.cos(a) * sz * 0.62 * (1 - squash)
        if y < 0: y *= 1.0 + 0.9 * (-y / (sz * 0.62)) ** 1.6
        x += sz * 0.18 * max(0, -y / sz) ** 2.2
        pts.append((c + x, c + r * 0.12 + y + bob * r + squash * sz * 0.62))
    d.polygon(pts, fill=(255, 89, 89) if tint else L.GOLD)
    W.eyes(im, c, r, open_, False, bob)
    # the flame sits in the middle of the logo square; this box leaves room round him
    box = im.crop((int(N * 0.10), int(N * 0.06), int(N * 0.90), int(N * 0.86)))
    return box.resize((size, size), Image.LANCZOS)
frames = []
for k in range(int(6 * FPS)):
    t = k / FPS
    out = shot.copy()
    for i, y in enumerate(YS):
        d = ImageDraw.Draw(out)
        d.rectangle((328, y - 2, 386, y + 54), fill=(17, 15, 13, 255))          # clear the old slot
        d.rectangle((331, y + 1, 381, y + 51), fill=(16, 20, 32, 255), outline=(200, 204, 214, 255))
        out.alpha_composite(bobby(t, SLOTS[i], 46, tint=(i == 2)), (334, y + 4))
        d = ImageDraw.Draw(out)
        if i == 1:
            d.rectangle((334, y + 3, 379, y + 48), outline=(8, 10, 16)); d.rectangle((335, y + 4, 378, y + 47), outline=(77, 166, 255))
        if i == 3:
            out.alpha_composite(Image.new('RGBA', (46, 46), (255, 176, 0, 56)), (334, y + 3))
            out.alpha_composite(Image.open(M + 'pack_lockbadge.tga').convert('RGBA').resize((16, 16), Image.LANCZOS), (336, y + 5))
        if i == 4: out.alpha_composite(Image.open(M + 'pack_rbadge.tga').convert('RGBA').resize((16, 16), Image.LANCZOS), (361, y + 5))
        if i == 5: out.alpha_composite(Image.open(M + 'pack_knownbadge.tga').convert('RGBA').resize((16, 16), Image.LANCZOS), (361, y + 5))
        if i == 6:
            f = ImageFont.truetype(L.FB, 13)
            d.text((377, y + 46), "125", font=f, fill=(255, 89, 89), anchor='rb', stroke_width=2, stroke_fill=(8, 10, 16))
    crop = out.crop((300, 140, 1130, 640)).convert('RGB')
    zoom = out.crop((325, 180, 390, 630)).convert('RGB').resize((195, 1350), Image.LANCZOS).crop((0, 0, 195, 500))
    fr = Image.new('RGB', (crop.width + 240, crop.height), (24, 26, 32)); fr.paste(crop, (0, 0)); fr.paste(zoom, (crop.width + 30, 0))
    frames.append(fr)
frames[0].save('/home/claude/aether-suite/mock/out_legend_bobby.gif', save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0)
frames[45].save('/tmp/lb.png')
