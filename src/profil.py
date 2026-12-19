"""Crée l'image de profil 1080 x 1080 (affichée en cercle par Instagram)."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import CREME, OR, VERT, _police  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
T = 1080
img = Image.new("RGB", (T, T), VERT)
d = ImageDraw.Draw(img)
c = T // 2
r = 400
d.ellipse((c - r, c - r, c + r, c + r), fill=OR)
d.ellipse((c - r + 34, c - r + 34, c + r - 34, c + r - 34), outline=CREME, width=16)
d.text((c, c + 10), "¢", font=_police("Inter-Bold.otf", 520), fill=CREME, anchor="mm")
img.save(ROOT / "marque" / "profil.jpg", "JPEG", quality=95)
print("marque/profil.jpg")
