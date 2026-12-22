"""Three takes on the blood (user Dec 22 03:35 "better, but not quite there"),
all playing the user's tube in order (calm at rest; a hit plays the strike
forward and back), rendered with the in-game logic (frames_ingame.py):
  A  the current crop (the calm vial's lower body), brightened to the
     richness of the user's 03:23 screenshot
  B  the whole vial: glass, the blood's wedge and the empty glass above it
  C  the band the 03:23 screenshot came from (1.26.0's crop)"""
import sys, subprocess, numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_ingame as IG
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/home/claude/aether-suite/mock/ref/blood_tube_60.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
SM = np.frombuffer(raw, np.uint8).reshape(-1, 360, 640, 3)
CROPS = {'A': (70, 218, 530, 262), 'B': (40, 136, 600, 274), 'C': (200, 205, 620, 272)}
GAIN = {'A': 1.9, 'B': 1.0, 'C': 1.0}
def atlas(take):
    cells = []
    for k in range(0, len(SM), 2):
        im = Image.fromarray(SM[k]).rotate(-4.3, resample=Image.BICUBIC, center=(320, 180)).crop(CROPS[take])
        c = cv2.resize(np.array(im).astype(np.float32), (256, 16), interpolation=cv2.INTER_AREA) * GAIN[take]
        cells.append(np.clip(c, 0, 255))
    rows = (len(cells) + 7) // 8; A = np.zeros((256, 2048, 4), np.float32); A[..., 3] = 255
    for i, c in enumerate(cells):
        r, k = divmod(i, 8); A[r * 16:(r + 1) * 16, k * 256:(k + 1) * 256, :3] = c
    return A
take = sys.argv[1]
IG.ATL['blood'] = atlas(take)
lab = {'A': 'A: the current crop, brightened', 'B': 'B: the whole vial (glass, blood, empty glass)', 'C': "C: your 03:23 screenshot's band"}[take]
src = open(IG.__file__).read()
IG.render.__globals__['power_label'] = lab
IG.render('take_' + take, 'mana')
