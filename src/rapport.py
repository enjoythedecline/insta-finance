"""Rapport hebdomadaire : abonnés, vues et engagement de @cenne.par.cenne.

Écrit rapports/AAAA-MM-JJ.md et met à jour data/abonnes.json.
Les vues et la portée demandent la permission instagram_manage_insights.
"""

import json
import os
import time
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
HOTE = os.environ.get("IG_API_HOST") or "graph.facebook.com"
API = f"https://{HOTE}/{os.environ.get('IG_API_VERSION') or 'v27.0'}"
JETON = os.environ["IG_ACCESS_TOKEN"]
IG_ID = os.environ["IG_USER_ID"]
ENTETE = {"Authorization": f"Bearer {JETON}"}
METRIQUES_POST = ["views", "reach", "likes", "comments", "saved", "shares"]


def get(chemin: str, **params) -> dict | None:
    r = requests.get(f"{API}/{chemin}", params=params, headers=ENTETE, timeout=30)
    if r.status_code >= 400:
        print(f"Avertissement : {chemin} -> {r.status_code} {r.text[:200]}")
        return None
    return r.json()


def stats_compte() -> dict:
    infos = get(IG_ID, fields="username,followers_count,media_count") or {}
    fin = int(time.time())
    debut = fin - 7 * 86400
    totaux = {}
    data = get(f"{IG_ID}/insights", metric="views,reach,accounts_engaged", period="day",
               metric_type="total_value", since=debut, until=fin)
    for m in (data or {}).get("data", []):
        totaux[m["name"]] = m.get("total_value", {}).get("value")
    return {**infos, **totaux}


def stats_posts() -> list[dict]:
    lignes = []
    for fichier in sorted((ROOT / "posts").glob("*/post.json")):
        post = json.loads(fichier.read_text(encoding="utf-8"))
        media = post.get("instagram_media_id")
        if not media:
            continue
        valeurs = {}
        data = get(f"{media}/insights", metric=",".join(METRIQUES_POST))
        for m in (data or {}).get("data", []):
            valeurs[m["name"]] = (m.get("values") or [{}])[0].get("value")
        if not valeurs:  # sans permission insights : au moins les j'aime et commentaires
            base = get(media, fields="like_count,comments_count") or {}
            valeurs = {"likes": base.get("like_count"), "comments": base.get("comments_count")}
        lignes.append({"date": fichier.parent.name, "titre": post["titre"], **valeurs})
    return lignes


def fmt(v) -> str:
    return "—" if v is None else f"{v:,}".replace(",", " ")


def main():
    aujourdhui = date.today().isoformat()
    compte = stats_compte()

    hist_fichier = ROOT / "data" / "abonnes.json"
    hist = json.loads(hist_fichier.read_text(encoding="utf-8")) if hist_fichier.exists() else []
    precedent = hist[-1]["abonnes"] if hist else None
    abonnes = compte.get("followers_count")
    if abonnes is not None:
        hist.append({"date": aujourdhui, "abonnes": abonnes})
        hist_fichier.write_text(json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")
    variation = "" if precedent is None or abonnes is None else f" ({abonnes - precedent:+d} cette semaine)"

    posts = stats_posts()
    posts_tries = sorted(posts, key=lambda p: p.get("views") or p.get("likes") or 0, reverse=True)

    md = [f"# Rapport du {aujourdhui} : @{compte.get('username', 'cenne.par.cenne')}", ""]
    md += [f"- **Abonnés :** {fmt(abonnes)}{variation}",
           f"- **Posts publiés :** {fmt(compte.get('media_count'))}",
           f"- **Vues (7 derniers jours) :** {fmt(compte.get('views'))}",
           f"- **Comptes atteints (7 jours) :** {fmt(compte.get('reach'))}",
           f"- **Comptes qui ont interagi (7 jours) :** {fmt(compte.get('accounts_engaged'))}", ""]
    if compte.get("views") is None:
        md += ["> Les vues et la portée ne sont pas disponibles : ajoute la permission "
               "`instagram_manage_insights` à l'app Meta, puis régénère le jeton.", ""]
    md += ["## Posts, du plus vu au moins vu", "",
           "| Date | Titre | Vues | Portée | J'aime | Comm. | Sauv. | Partages |",
           "|---|---|---|---|---|---|---|---|"]
    for p in posts_tries:
        md.append(f"| {p['date']} | {p['titre']} | {fmt(p.get('views'))} | {fmt(p.get('reach'))} | "
                  f"{fmt(p.get('likes'))} | {fmt(p.get('comments'))} | {fmt(p.get('saved'))} | {fmt(p.get('shares'))} |")

    sortie = ROOT / "rapports" / f"{aujourdhui}.md"
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            f.write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
