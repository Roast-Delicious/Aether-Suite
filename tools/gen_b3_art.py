# B3 window art (user Dec 15 08:12-09:14, mocks mock/windows_wispy.py 'mist',
# mock/windows_close_inset.py 'groove_gold_lt'):
#   win_mist.tga         256 x 256 tileable haze, white with alpha (tinted in game)
#   win_x_gold.tga       close X cut into the box: lighter gold, darker along the
#   win_x_gold_hot.tga   top of each stroke, lit along the bottom; _hot = hover
#   win_max_gold(_hot)   maximize (square), same cut
#   win_min_gold(_hot)   minimize (bar), same cut
#   win_soft_corner.tga  32 x 32: a soft pane's corner (Dec 15 11:26), white; alpha
#                        s(x) * s(y), s linear 0 at the outer corner to 1 inside
# 64 x 64, the symbol drawn in the middle 40 px. TGA: bottom-left origin.
import sys, struct, os
import numpy as np
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/brand/AetherHub/Media'

def write_rgba(path, im):
    a = np.array(im.convert('RGBA'))
    h, w = a.shape[:2]
    bgra = a[::-1][..., [2, 1, 0, 3]]
    hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)
    with open(path, 'wb') as fh: fh.write(hdr); fh.write(bgra.tobytes())

def mist(N=256):
    """Periodic (wraps on both axes) soft noise: Gaussian-filtered white noise."""
    def tile(seed, cutoff):
        rng = np.random.default_rng(seed)
        f = np.fft.fft2(rng.standard_normal((N, N)))
        ky, kx = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N), indexing='ij')
        f *= np.exp(-(kx ** 2 + ky ** 2) / (2 * cutoff ** 2))
        n = np.real(np.fft.ifft2(f)); return (n - n.min()) / (n.max() - n.min())
    n = 0.7 * tile(1, 0.012) + 0.3 * tile(2, 0.03)
    n = (n - n.min()) / (n.max() - n.min())
    a = np.clip((n - 0.2) / 0.6, 0, 1) ** 1.3
    out = np.zeros((N, N, 4), np.uint8); out[..., :3] = 255; out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out)

SS = 4
def symbol(kind, hot):
    S = 64 * SS
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # Look B of mock/close_x_gold.py (user Dec 15 15:46): Aether gold with a
    # faint cut (was base 205,145,20, dark x0.35, cut 0.45 wide: read as dark).
    base = (255, 222, 120) if hot else (255, 186, 30)
    dark = tuple(int(c * 0.7) for c in base); lite = (255, 240, 170)
    c = S / 2; k = 15 * SS; w = int(5.5 * SS); o = int(1.6 * SS)
    def shape(dx, dy, col, width):
        if kind == 'x':
            d.line([c - k + dx, c - k + dy, c + k + dx, c + k + dy], fill=col, width=width)
            d.line([c - k + dx, c + k + dy, c + k + dx, c - k + dy], fill=col, width=width)
        elif kind == 'max':
            d.rectangle([c - k + dx, c - k + dy, c + k + dx, c + k + dy], outline=col, width=width)
        else:
            d.line([c - k + dx, c + k * 0.5 + dy, c + k + dx, c + k * 0.5 + dy], fill=col, width=width)
    shape(0, -o, dark + (255,), w)
    shape(0, o, lite + (200,), int(w * 0.6))
    shape(0, 0, base + (255,), w)
    shape(0, -o, dark + (200,), int(w * 0.25))
    return L.resize((64, 64), Image.LANCZOS)

os.makedirs(OUT, exist_ok=True)
write_rgba(OUT + '/win_mist.tga', mist())
for kind, name in (('x', 'x'), ('max', 'max'), ('min', 'min')):
    write_rgba(OUT + '/win_%s_gold.tga' % name, symbol(kind, False))
    write_rgba(OUT + '/win_%s_gold_hot.tga' % name, symbol(kind, True))
N = 32
t = np.clip((np.arange(N) + 0.5) / N, 0, 1); sm = t      # linear, like the edges (SetGradient)
a = np.outer(sm, sm)                     # top-left corner: rows top->bottom, cols left->right
out = np.zeros((N, N, 4), np.uint8); out[..., :3] = 255; out[..., 3] = (a * 255).astype(np.uint8)
write_rgba(OUT + '/win_soft_corner.tga', Image.fromarray(out))
print('wrote B3 art to', OUT)
