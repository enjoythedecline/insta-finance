"""Crée l'image d'un post Instagram (1080 x 1350) à partir d'un dictionnaire de post."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"

W, H = 1080, 1350
MARGE = 96

# Charte graphique : vert sapin et crème, accent doré
CREME = (245, 239, 224)
VERT = (31, 77, 58)
VERT_CLAIR = (58, 110, 88)
OR = (217, 164, 65)
TEXTE = (33, 37, 34)

COMPTE = "@cenne.par.cenne"


def _police(nom: str, taille: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / nom), taille)


def _couper(draw, texte: str, police, largeur_max: int) -> list[str]:
    """Coupe un texte en lignes qui tiennent dans largeur_max pixels."""
    # Espaces insécables du français : pas de « : » ou de « $ » seul en début de ligne
    for signe in (" :", " ?", " !", " ;", " $", " %", " »"):
        texte = texte.replace(signe, "\u00a0" + signe[1:])
    texte = texte.replace("« ", "«\u00a0")
    mots, lignes, courante = [m for m in texte.split(" ") if m], [], ""
    for mot in mots:
        essai = f"{courante} {mot}".strip()
        if draw.textlength(essai, font=police) <= largeur_max:
            courante = essai
        else:
            if courante:
                lignes.append(courante)
            courante = mot
    if courante:
        lignes.append(courante)
    return lignes


def _titre_adapte(draw, titre: str, largeur: int, hauteur_max: int):
    """Plus grande taille de titre qui tient dans la zone prévue."""
    for taille in range(96, 47, -4):
        police = _police("Inter-Bold.otf", taille)
        lignes = _couper(draw, titre, police, largeur)
        if len(lignes) * int(taille * 1.15) <= hauteur_max:
            return police, lignes, int(taille * 1.15)
    police = _police("Inter-Bold.otf", 48)
    return police, _couper(draw, titre, police, largeur), int(48 * 1.15)


def _piece(draw, cx: int, cy: int, r: int):
    """Petite pièce dorée stylisée (le logo)."""
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=OR)
    draw.ellipse((cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6), outline=CREME, width=3)
    police = _police("Inter-Bold.otf", int(r * 1.1))
    draw.text((cx, cy), "¢", font=police, fill=CREME, anchor="mm")


def render(post: dict, sortie: Path) -> Path:
    img = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(img)
    largeur = W - 2 * MARGE

    # Bandeau du haut
    d.rectangle((0, 0, W, 18), fill=VERT)

    # Étiquette de catégorie
    police_cat = _police("Inter-SemiBold.otf", 30)
    cat = post["categorie"].upper()
    tw = d.textlength(cat, font=police_cat)
    y = 110
    d.rounded_rectangle((MARGE, y, MARGE + tw + 48, y + 58), radius=29, fill=VERT)
    d.text((MARGE + 24, y + 29), cat, font=police_cat, fill=CREME, anchor="lm")

    # Titre
    y += 110
    police_t, lignes_t, pas_t = _titre_adapte(d, post["titre"], largeur, 380)
    for ligne in lignes_t:
        d.text((MARGE, y), ligne, font=police_t, fill=VERT)
        y += pas_t

    # Trait doré
    y += 30
    d.rectangle((MARGE, y, MARGE + 120, y + 8), fill=OR)
    y += 60

    # Points clés
    police_p = _police("Inter-Regular.otf", 40)
    pas_p = 54
    for point in post["points"]:
        lignes = _couper(d, point, police_p, largeur - 56)
        d.ellipse((MARGE, y + 14, MARGE + 22, y + 36), fill=OR)
        for ligne in lignes:
            d.text((MARGE + 56, y), ligne, font=police_p, fill=TEXTE)
            y += pas_p
        y += 26

    # Pied de page
    d.rectangle((0, H - 150, W, H), fill=VERT)
    _piece(d, MARGE + 34, H - 75, 34)
    police_c = _police("Inter-SemiBold.otf", 36)
    d.text((MARGE + 90, H - 75), COMPTE, font=police_c, fill=CREME, anchor="lm")
    police_s = _police("Inter-Regular.otf", 28)
    d.text((W - MARGE, H - 75), "Sauvegarde ce post", font=police_s, fill=(200, 220, 205), anchor="rm")

    sortie.parent.mkdir(parents=True, exist_ok=True)
    img.save(sortie, "JPEG", quality=92)  # Instagram accepte seulement le JPEG
    return sortie


# ---------------------------------------------------------------------------
# Carrousels
# ---------------------------------------------------------------------------

def _fond(numero: int | None, total: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 18), fill=VERT)
    # Pied de page commun
    d.rectangle((0, H - 130, W, H), fill=VERT)
    _piece(d, MARGE + 30, H - 65, 30)
    d.text((MARGE + 80, H - 65), COMPTE, font=_police("Inter-SemiBold.otf", 32), fill=CREME, anchor="lm")
    if numero is not None:
        d.text((W - MARGE, H - 65), f"{numero}/{total}", font=_police("Inter-SemiBold.otf", 30),
               fill=(200, 220, 205), anchor="rm")
    return img, d


def _couverture(post: dict, total: int) -> Image.Image:
    img, d = _fond(1, total)
    largeur = W - 2 * MARGE
    police_cat = _police("Inter-SemiBold.otf", 30)
    cat = post["categorie"].upper()
    tw = d.textlength(cat, font=police_cat)
    y = 150
    d.rounded_rectangle((MARGE, y, MARGE + tw + 48, y + 58), radius=29, fill=VERT)
    d.text((MARGE + 24, y + 29), cat, font=police_cat, fill=CREME, anchor="lm")
    y += 130
    police_t, lignes, pas = _titre_adapte(d, post["titre"], largeur, 560)
    for ligne in lignes:
        d.text((MARGE, y), ligne, font=police_t, fill=VERT)
        y += pas
    y += 40
    d.rectangle((MARGE, y, MARGE + 120, y + 8), fill=OR)
    if post.get("accroche"):
        y += 50
        police_a = _police("Inter-Regular.otf", 40)
        for ligne in _couper(d, post["accroche"], police_a, largeur):
            d.text((MARGE, y), ligne, font=police_a, fill=TEXTE)
            y += 54
    # Invitation à glisser
    d.rounded_rectangle((W - MARGE - 250, H - 250, W - MARGE, H - 172), radius=39, fill=OR)
    d.text((W - MARGE - 125, H - 211), "Glisse  →", font=_police("Inter-Bold.otf", 34), fill=VERT, anchor="mm")
    return img


def _diapo(diapo: dict, numero: int, total: int) -> Image.Image:
    img, d = _fond(numero, total)
    largeur = W - 2 * MARGE
    police_t = _police("Inter-Bold.otf", 72)
    police_p = _police("Inter-Regular.otf", 48)
    lignes_t = _couper(d, diapo["titre"], police_t, largeur)
    lignes_p = _couper(d, diapo["texte"], police_p, largeur)
    hauteur = 200 + len(lignes_t) * 86 + 50 + len(lignes_p) * 68
    y = max(120, (H - 130 - hauteur) // 2)  # bloc centré verticalement
    d.text((MARGE, y), f"{numero - 1:02d}", font=_police("Inter-Bold.otf", 150), fill=OR)
    y += 200
    for ligne in lignes_t:
        d.text((MARGE, y), ligne, font=police_t, fill=VERT)
        y += 86
    y += 50
    for ligne in lignes_p:
        d.text((MARGE, y), ligne, font=police_p, fill=TEXTE)
        y += 68
    return img


def _fin(numero: int, total: int) -> Image.Image:
    img, d = _fond(numero, total)
    c = W // 2
    _piece(d, c, 360, 110)
    police = _police("Inter-Bold.otf", 70)
    y = 560
    for ligne in ["Ça t'a aidé ?", "Sauvegarde-le", "pour plus tard."]:
        d.text((c, y), ligne, font=police, fill=VERT, anchor="mm")
        y += 90
    y += 40
    d.text((c, y), "Partage-le à quelqu'un qui en a besoin", font=_police("Inter-Regular.otf", 38), fill=TEXTE, anchor="mm")
    y += 110
    d.rounded_rectangle((c - 330, y - 45, c + 330, y + 45), radius=45, fill=VERT)
    d.text((c, y), f"Abonne-toi à {COMPTE}", font=_police("Inter-SemiBold.otf", 36), fill=CREME, anchor="mm")
    return img


def render_carrousel(post: dict, dossier: Path) -> list[Path]:
    """Crée les diapos 01.jpg, 02.jpg... dans dossier et retourne leurs chemins."""
    total = len(post["diapos"]) + 2
    images = [_couverture(post, total)]
    images += [_diapo(dp, i + 2, total) for i, dp in enumerate(post["diapos"])]
    images.append(_fin(total, total))
    dossier.mkdir(parents=True, exist_ok=True)
    chemins = []
    for i, img in enumerate(images, 1):
        chemin = dossier / f"{i:02d}.jpg"
        img.save(chemin, "JPEG", quality=92)
        chemins.append(chemin)
    return chemins
