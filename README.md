# Cenne par cenne : posts Instagram automatiques

Génère et publie automatiquement des posts de finance personnelle (Québec) pour @cenne.par.cenne, 3 fois par semaine.

- `src/render.py` : crée les diapos du carrousel en 1080 x 1350 (couverture, 4-5 étapes, diapo finale), vert sapin, crème et doré.
- `src/profil.py` : crée l'image de profil (`marque/profil.jpg`).
- `src/generate.py` : rédige un carrousel avec l'API Claude (mots-clés et texte alternatif inclus), crée les images, met à jour `data/historique.json`.
- `src/publish.py` : publie le carrousel via l'API Instagram (connexion unifiée, sans page Facebook).
- `.github/workflows/publier.yml` : génère et publie lundi, mercredi et vendredi à 11 h (Montréal).
- `src/rapport.py` et `.github/workflows/rapport.yml` : rapport chaque dimanche à 9 h dans `rapports/` (abonnés, vues, engagement par post).
- `samples/` : premier lot de 5 posts pour valider le style.

## Secrets GitHub à configurer

| Secret | Rôle |
|---|---|
| `ANTHROPIC_API_KEY` | Rédaction des posts avec Claude |
| `IG_ACCESS_TOKEN` | Jeton système généré dans « API setup with Unified login » (n'expire pas) |
| `IG_USER_ID` | Identifiant du compte Instagram (affiché à côté du compte dans le tableau de bord Meta) |

Le dépôt doit être public : Instagram télécharge l'image depuis une adresse publique (raw.githubusercontent.com). Aucune clé n'est stockée dans le code.

## Lancer en local

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # clé de la Console Claude
python src/generate.py
```
