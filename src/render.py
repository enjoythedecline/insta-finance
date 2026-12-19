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
    mots, lignes, courante = texte.split(), [], ""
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
