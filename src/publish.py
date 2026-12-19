"""Publie un post sur Instagram via l'API Instagram (connexion Instagram).

Usage : python src/publish.py posts/AAAA-MM-JJ
Variables d'environnement :
  IG_ACCESS_TOKEN   jeton longue durée du compte Instagram (obligatoire)
  IMAGE_BASE_URL    adresse publique de la racine du dépôt, par exemple
                    https://raw.githubusercontent.com/enjoythedecline/insta-finance/main
                    (par défaut, construite à partir de GITHUB_REPOSITORY)
  IG_API_VERSION    version de l'API (par défaut v27.0)
  IG_API_HOST       graph.facebook.com (connexion unifiée, par défaut) ou graph.instagram.com
  IG_USER_ID        identifiant du compte Instagram (obligatoire avec graph.facebook.com)
"""

import json
import os
import sys
import time
from pathlib import Path

import requests

HOTE = os.environ.get("IG_API_HOST") or "graph.facebook.com"
API = f"https://{HOTE}/{os.environ.get('IG_API_VERSION') or 'v27.0'}"


def _verifier(r: requests.Response) -> dict:
    if r.status_code >= 400:
        raise RuntimeError(f"Erreur Instagram {r.status_code} : {r.text}")
    return r.json()


def legende_complete(post: dict) -> str:
    return f"{post['legende']}\n\n{' '.join(post['hashtags'])}"


def attendre_image(url: str, essais: int = 20) -> None:
    """Attend que l'image soit accessible publiquement (après le push GitHub)."""
    for _ in range(essais):
        r = requests.head(url, timeout=20)
        if r.status_code == 200:
            return
        time.sleep(6)
    raise RuntimeError(f"Image introuvable à l'adresse publique : {url}")


def publier(dossier: Path) -> str:
    jeton = os.environ["IG_ACCESS_TOKEN"]
    entete = {"Authorization": f"Bearer {jeton}"}
    base = os.environ.get("IMAGE_BASE_URL") or (
        f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/main"
    )
    post = json.loads((dossier / "post.json").read_text(encoding="utf-8"))
    url_image = f"{base}/{dossier.as_posix()}/image.jpg"
    attendre_image(url_image)

    ig_id = os.environ.get("IG_USER_ID")
    if not ig_id:
        moi = _verifier(requests.get(f"{API}/me", params={"fields": "user_id"}, headers=entete, timeout=30))
        ig_id = moi["user_id"]
    compte = _verifier(requests.get(f"{API}/{ig_id}", params={"fields": "username"}, headers=entete, timeout=30))

    conteneur = _verifier(requests.post(
        f"{API}/{ig_id}/media",
        headers=entete,
        data={"image_url": url_image, "caption": legende_complete(post)},
        timeout=60,
    ))["id"]

    # Attendre que Meta ait traité l'image
    for _ in range(30):
        etat = _verifier(requests.get(f"{API}/{conteneur}", params={"fields": "status_code"}, headers=entete, timeout=30))
        if etat.get("status_code") == "FINISHED":
            break
        if etat.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram a refusé l'image : {etat}")
        time.sleep(5)

    media = _verifier(requests.post(
        f"{API}/{ig_id}/media_publish", headers=entete, data={"creation_id": conteneur}, timeout=60,
    ))["id"]

    post["instagram_media_id"] = media
    (dossier / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Publié sur @{compte.get('username')} : média {media}")
    return media


if __name__ == "__main__":
    publier(Path(sys.argv[1]))
