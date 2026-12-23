"""Step 1: cut the sinner out of the 39137 x 22279 Commons scan, turn the music upright, find dark note heads.
python find_heads.py The_Garden_of_earthly_delights.jpg   ->  upright.png, pts.json"""
import sys, json, cv2, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
scan = Image.open(sys.argv[1])
region = cv2.cvtColor(np.array(scan.crop((29700, 11500, 35700, 17500))), cv2.COLOR_RGB2BGR)   # lower-left of the Hell panel
cv2.imwrite('region.jpg', region, [cv2.IMWRITE_JPEG_QUALITY, 93])
patch = cv2.resize(region[4450:5050, 1600:2200], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)  # the buttocks, 3x
M = cv2.getRotationMatrix2D((900, 900), 288, 1.0)                         # turn the staves horizontal, stems up
upright = cv2.warpAffine(patch, M, (1800, 1800))[300:1500, 150:1650]
cv2.imwrite('upright.png', upright)
g = cv2.cvtColor(upright, cv2.COLOR_BGR2GRAY).astype(np.float32)
skin = cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))  # skin tone without the ink
ink = (((skin - g) > 60) & (g < 95)).astype(np.uint8) * (cv2.GaussianBlur(skin, (0, 0), 8) > 110)
heads = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
n, lab, st, cen = cv2.connectedComponentsWithStats(heads)
pts = [(float(cen[i][0]), float(cen[i][1]), int(st[i, 4])) for i in range(1, n) if st[i, 4] > 150]
json.dump(pts, open('pts.json', 'w')); print(len(pts), 'ink blobs')
