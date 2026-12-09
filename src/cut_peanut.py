import cv2, numpy as np
from PIL import Image
SRC = "C:/Users/twolo/AppData/Local/Temp/claude/7c256e75e7f278a8/1fcea26e-d7a5-4164-82c3-879dbb47354d/images/5.png"
K = 4
src = cv2.imread(SRC)
big = cv2.resize(src, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
h, w = big.shape[:2]
mask = np.full((h, w), cv2.GC_BGD, np.uint8)
x0, y0, x1, y1 = 78 * K, 92 * K, 252 * K, 349 * K
mask[y0:y1, x0:x1] = cv2.GC_PR_FGD
hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
sat, val = hsv[..., 1], hsv[..., 2]
# sure background inside the box: the set's flat greys and whites, away from the face
grey = (sat < 28) & (val > 95)
mask[(mask == cv2.GC_PR_FGD) & grey] = cv2.GC_PR_BGD
rim = np.zeros((h, w), bool); rim[322 * K:, :] = True          # the dark rim of the hole he sits in
mask[rim & (val < 92)] = cv2.GC_BGD
strip = np.zeros((h, w), bool); strip[312 * K:336 * K, :] = True  # the white band of the desk behind him
mask[strip & (sat < 46) & (val > 150)] = cv2.GC_BGD
# sure foreground: the shell's tan and the cap's colours
core = np.zeros((h, w), bool)
core[130 * K:330 * K, 105 * K:225 * K] = True
mask[core & (sat > 70)] = cv2.GC_FGD
face = np.zeros((h, w), bool); face[165 * K:250 * K, 118 * K:215 * K] = True   # eyes, mouth, teeth: inside the shell
mask[face] = cv2.GC_FGD
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(big, mask, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
m = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
# keep the one big piece, fill its holes, smooth its edge
n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
m = (lab == keep).astype(np.uint8)
ff = m.copy(); pad = cv2.copyMakeBorder(ff, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
cv2.floodFill(pad, None, (0, 0), 2); holes = (pad[1:-1, 1:-1] == 0); m[holes] = 1
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
# the propeller's blade: a thin dark wedge the smoothing would eat, put back by its colour
blade = np.zeros((h, w), bool); blade[92 * K:121 * K, 108 * K:162 * K] = True
blade &= (val < 80)
bl = cv2.morphologyEx(blade.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
m = np.maximum(m, bl)
a = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), 2.6)
a = np.clip((a.astype(np.float32) - 104) * 2.2, 0, 255).astype(np.uint8)   # pull the edge in a touch: no grey halo
rgba = np.dstack([cv2.cvtColor(big, cv2.COLOR_BGR2RGB), a])
ys, xs = np.where(a > 8)
box = (max(0, xs.min() - 8), max(0, ys.min() - 8), min(w, xs.max() + 9), y1)
out = Image.fromarray(rgba).crop(box)
out.save("peanut_cut.png"); print(out.size, box)
small = out.resize((372, round(out.height * 372 / out.width)), Image.LANCZOS)
small.save("C:/Dev/aaronstools-dev/img/peanut.webp", "WEBP", quality=90, method=6); print("webp", small.size)
chk = Image.new("RGB", (out.width * 2 + 60, out.height + 40), (11, 11, 14))
chk.paste(out, (20, 20), out)
lite = Image.new("RGB", out.size, (200, 60, 60)); chk.paste(lite, (out.width + 40, 20)); chk.paste(out, (out.width + 40, 20), out)
chk.thumbnail((1400, 1100)); chk.save("peanut_chk.png")
