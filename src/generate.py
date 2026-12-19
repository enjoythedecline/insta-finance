"""Génère un nouveau post (texte + image) avec l'API Claude.

Usage : python src/generate.py
Écrit le carrousel dans posts/AAAA-MM-JJ/ (post.json + 01.jpg, 02.jpg...) et l'ajoute à data/historique.json.
"""

import json
import os
import random
import sys
from datetime import date
from pathlib import Path

import anthropic
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import render_carrousel  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HISTORIQUE = ROOT / "data" / "historique.json"

CATEGORIES = [
    "Budget", "Épargne", "Placements", "Dettes", "Impôts",
    "Maison", "Retraite", "Consommation", "Crédit", "Psychologie de l'argent",
]

SYSTEME = """Tu écris pour @cenne.par.cenne, un compte Instagram de finance personnelle pour le Québec.
Public : jeunes adultes québécois (20 à 40 ans) qui veulent mieux gérer leur argent.
Ton : accessible, encourageant, une touche d'humour, en français québécois naturel (tutoiement, expressions
d'ici avec modération : « char », « magasiner », « pis »). Jamais vulgaire.

Règles de contenu :
Format : un carrousel Instagram.
- Un seul sujet concret et exact par carrousel, adapté au Canada et au Québec (CELI, REER, CELIAPP, RRQ, Revenu Québec, ARC...).
- N'invente aucun chiffre. Si tu cites un plafond ou un taux qui change chaque année, reste général
  ou mentionne l'année uniquement si tu en es certain.
- Pas de conseil personnalisé de placement, pas de promesse de rendement, pas de produit ou d'institution nommée.
- Titre (diapo de couverture) : 40 à 70 caractères, accrocheur, qui donne envie de glisser
  (liste chiffrée, erreur à éviter, question, promesse concrète).
- Accroche : une phrase de 30 à 70 caractères sous le titre.
- Diapos : 4 ou 5 étapes. Chaque diapo a un titre de 15 à 45 caractères et un texte de 60 à 150 caractères,
  sans emoji. Une idée par diapo, dans un ordre logique.
- Mots-clés : 3 à 5 expressions que les gens tapent dans la recherche Instagram (ex. « budget Québec »,
  « CELI débutant »). La première phrase de la légende doit en contenir au moins une naturellement.
- Texte alternatif : une description claire du carrousel (100 à 250 caractères) pour l'accessibilité et la recherche.
- Légende : 3 courts paragraphes (450 à 800 caractères), quelques emojis, se termine par un appel à l'action
  (commenter, sauvegarder ou partager).
- Hashtags : 6 à 8, en minuscules sauf sigles, incluant toujours #financepersonnelle et #quebec."""


class Diapo(BaseModel):
    titre: str
    texte: str


class Post(BaseModel):
    categorie: str = Field(description="Une des catégories proposées")
    titre: str
    accroche: str
    diapos: list[Diapo]
    legende: str
    hashtags: list[str]
    mots_cles: list[str]
    texte_alt: str


def charger_historique() -> list[dict]:
    if HISTORIQUE.exists():
        return json.loads(HISTORIQUE.read_text(encoding="utf-8"))
    return []


def generer_post(historique: list[dict]) -> Post:
    recents = [h["titre"] for h in historique[-40:]]
    cats_recentes = [h["categorie"] for h in historique[-3:]]
    choix = [c for c in CATEGORIES if c not in cats_recentes] or CATEGORIES
    categorie = random.choice(choix)

    demande = (
        f"Écris le prochain post dans la catégorie « {categorie} ».\n\n"
        "Sujets déjà publiés (ne les répète pas, trouve un angle nouveau) :\n"
        + ("\n".join(f"- {t}" for t in recents) if recents else "- aucun pour l'instant")
    )

    client = anthropic.Anthropic()
    reponse = client.messages.parse(
        model="claude-opus-5-5",
        max_tokens=16000,
        system=SYSTEME,
        messages=[{"role": "user", "content": demande}],
        output_format=Post,
        output_config={"effort": "medium"},
    )
    if reponse.stop_reason == "refusal" or reponse.parsed_output is None:
        raise RuntimeError(f"Génération impossible (stop_reason={reponse.stop_reason})")
    post = reponse.parsed_output
    if len(post.diapos) > 6:
        post.diapos = post.diapos[:6]
    # Un hashtag ne peut pas contenir d'espace
    post.hashtags = ["#" + h.lstrip("#").replace(" ", "") for h in post.hashtags]
    return post


def main() -> Path:
    historique = charger_historique()
    post = generer_post(historique)

    dossier = ROOT / "posts" / date.today().isoformat()
    dossier.mkdir(parents=True, exist_ok=True)
    data = post.model_dump()
    (dossier / "post.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    render_carrousel(data, dossier)

    historique.append({"date": date.today().isoformat(), "categorie": post.categorie, "titre": post.titre})
    HISTORIQUE.parent.mkdir(parents=True, exist_ok=True)
    HISTORIQUE.write_text(json.dumps(historique, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Post créé : {dossier}")
    sortie_gh = os.environ.get("GITHUB_OUTPUT")
    if sortie_gh:
        with open(sortie_gh, "a", encoding="utf-8") as f:
            f.write(f"dossier={dossier.relative_to(ROOT)}\n")
    return dossier


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        sys.exit("ERREUR : le secret ANTHROPIC_API_KEY est vide ou introuvable. "
                 "Crée-le dans Settings > Secrets and variables > Actions > onglet Secrets > Repository secrets.")
    try:
        main()
    except anthropic.AuthenticationError:
        sys.exit("ERREUR : clé ANTHROPIC_API_KEY invalide ou absente. Vérifie le secret GitHub.")
    except anthropic.PermissionDeniedError as e:
        sys.exit(f"ERREUR : accès refusé par l'API Claude ({e.message}).")
    except anthropic.BadRequestError as e:
        msg = e.message
        if "credit" in msg.lower():
            sys.exit("ERREUR : plus de crédit sur la Console Claude. Ajoute du crédit dans Billing.")
        sys.exit(f"ERREUR : requête refusée par l'API Claude ({msg}).")
    except anthropic.APIStatusError as e:
        sys.exit(f"ERREUR : l'API Claude a répondu {e.status_code} ({e.message}).")
