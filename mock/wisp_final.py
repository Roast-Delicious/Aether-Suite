# Wisp C, final look (user, Dec 8 15:27 "I love C"): the orbit lowered 0.09
# so the ring sits round his waist and his smile shows. Blink with a squash,
# a gentle bob, and a glance. GIFs: the Hub crest (92 px) and the minimap
# button (42 px) at real size on the user's screenshot, and a 3x zoom.
import math
from PIL import Image, ImageDraw, ImageFont
import logo_ideas as L, wisp_blink as W
N = L.N
def orbit_dy(im, color, tilt=-14, rx=0.42, ry=0.12, w=0.03, front=True, cut=None, dy=0.09):
    c = N / 2; cy = c + dy * N
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
    od.ellipse((c - N * rx, cy - N * ry, c + N * rx, cy + N * ry), outline=color, width=int(N * w))
    m = Image.new('L', im.size, 0); md = ImageDraw.Draw(m)
    md.rectangle((0, cy, N, N) if front else (0, 0, N, cy), fill=255)
    o.putalpha(Image.composite(o.split()[3], Image.new('L', im.size, 0), m))
    return o.rotate(tilt, resample=Image.BICUBIC, center=(c, cy))
L.orbit = orbit_dy
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(L.FB, s)
    fr = W.frames('C')
    shot = Image.open('/home/claude/aether-suite/mock/ref_hub_start.png').convert('RGBA')
    (cx, cy), sz = L.CREST; (mx, my), ms = L.MMB
    out = []
    for f in fr:
        b = shot.copy(); dd = ImageDraw.Draw(b)
        for (x, y), s in (((cx, cy), sz), ((mx, my), ms)):
            dd.ellipse((x - s // 2 - 1, y - s // 2 - 1, x + s // 2 + 1, y + s // 2 + 1), fill=(20, 24, 34, 255))
            lg = f.resize((s, s), Image.LANCZOS); b.alpha_composite(lg, (x - s // 2, y - s // 2))
        hub = b.crop((40, 150, 330, 270)).convert('RGB'); mm = b.crop((1540, 230, 1640, 330)).convert('RGB')
        big = f.resize((300, 300), Image.LANCZOS)
        canvas = Image.new('RGB', (760, 360), (24, 26, 32)); d = ImageDraw.Draw(canvas)
        d.text((20, 10), 'Wisp C: 3x', font=F(15), fill=(225, 228, 236)); canvas.paste(big, (20, 36), big)
        d.text((360, 10), 'Real size: Hub crest and minimap button', font=F(15), fill=(225, 228, 236))
        canvas.paste(hub, (360, 40)); canvas.paste(mm, (360, 180))
        out.append(canvas)
    out[0].save('/home/claude/aether-suite/mock/out_wisp_C_final.gif', save_all=True, append_images=out[1:], duration=1000 // W.FPS, loop=0)
