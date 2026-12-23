# Unit frame marks (user, Dec 23 08:47-10:38; mockups mock/skull_marks.py and
# mock/skull_pulse.py): a sculpted skull and crossbones on top of the crest,
# rendered from mock/skull3d.c. (Until 1.28.2: gold wings, a feather, and a
# crown; see art-archive/.)
#   mark_elite      bone skull, gold bones, ember eyes
#   mark_rare       pale ghost, blue eyes, a blood star on its brow
#   mark_rareelite  the same with gold bones
#   mark_boss       horns, red eyes, gold bones
#   mark_rareglow   the star burning: only the part that differs from
#                   mark_rare, laid over it and faded in and out (one file
#                   for both rares)
#   ..._s           the same at half size, for the target of target
#   badge_skull     a boss's level: a red badge with a bone-white skull
# Colors are baked in (vertex color white).
import os, struct, subprocess, tempfile, cv2, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.realpath(__file__))
OUT = os.path.join(HERE, '..', 'AetherHub', 'Media', '')
SS = 4

def write_tga(path, im):
    a = np.asarray(im.convert('RGBA'))
    h, w = a.shape[:2]
    bgra = a[::-1][..., [2, 1, 0, 3]]
    hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)
    with open(path, 'wb') as fh: fh.write(hdr); fh.write(bgra.tobytes())

TMP = tempfile.mkdtemp(); EXE = os.path.join(TMP, 's')
subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', os.path.join(HERE, '..', 'mock', 'skull3d.c'), '-o', EXE, '-lm'])
def render(jaw, mat, bones, eyes, horns, sigil, N=768):      # -> premultiplied float RGBA, with a soft dark edge
    raw = os.path.join(TMP, 'x.raw')
    subprocess.check_call([EXE, raw] + [str(v) for v in (N, jaw, mat, bones, eyes, horns, 1, sigil)])
    a = np.fromfile(raw, np.uint8).reshape(N, N, 4).astype(np.float32); al = a[..., 3]
    sh = cv2.GaussianBlur(cv2.dilate(al, np.ones((9, 9), np.uint8)), (0, 0), 11) * .92
    return np.dstack([a[..., :3] * (al[..., None] / 255), np.maximum(al, sh)])
def save(name, pm):
    for n, end in ((128, ''), (64, '_s')):
        k = cv2.resize(pm, (n, n), interpolation=cv2.INTER_AREA); al = np.maximum(k[..., 3:] / 255, 1e-3)
        im = Image.fromarray(np.clip(np.round(np.dstack([k[..., :3] / al, k[..., 3]])), 0, 255).astype(np.uint8))
        write_tga(OUT + name + end + '.tga', im)

def skull():          # fills the badge disc (64 x 64)
    M = 64; L = Image.new('RGBA', (M * SS, M * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, k = M / 2, M / 29                              # the mockup's badge was 29 across
    RED, BONE = (200, 40, 40, 255), (245, 240, 230, 255)
    def E(x0, y0, x1, y1, f): d.ellipse([v * SS for v in (x0, y0, x1, y1)], fill=f)
    E(0, 0, M, M, RED)
    h = 7 * k; E(c - h, c - h - 2 * k, c + h, c + h - 3 * k, BONE)
    d.rectangle([v * SS for v in (c - 4 * k, c + 2 * k, c + 4 * k, c + 7 * k)], fill=BONE)
    for ex in (-3, 3): E(c + (ex - 2) * k, c - 3 * k, c + (ex + 2) * k, c + 1 * k, RED)
    for tx in (-2, 0, 2):
        d.line([((c + tx * k) * SS, (c + 4 * k) * SS), ((c + tx * k) * SS, (c + 7 * k) * SS)], fill=RED, width=int(k * SS))
    return L.resize((M, M), Image.LANCZOS)

if __name__ == '__main__':
    write_tga(OUT + 'badge_skull.tga', skull())
    save('mark_elite', render(.4, 0, 3, 1, 0, 0))
    rare = render(.4, 2, 2, 2, 0, 3); save('mark_rare', rare)
    save('mark_rareelite', render(.4, 2, 3, 2, 0, 3))
    save('mark_boss', render(.5, 0, 3, 3, 1, 0))
    hot = render(.4, 2, 2, 2, 0, 1)
    d = np.abs(hot - rare).max(axis=2)
    m = np.clip(cv2.GaussianBlur(cv2.dilate((d > 3).astype(np.float32), np.ones((9, 9), np.uint8)), (0, 0), 4), 0, 1)
    save('mark_rareglow', hot * m[..., None])
    print('ok, the star covers %.0f%% of the box' % (100 * m.mean()))
