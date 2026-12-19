# Cenne par cenne : posts Instagram automatiques

Génère et publie automatiquement des posts de finance personnelle (Québec) pour @cenne.par.cenne, 3 fois par semaine.

- `src/render.py` : crée l'image 1080 x 1350 (vert sapin, crème, doré).
- `src/generate.py` : rédige un post avec l'API Claude, crée l'image, met à jour `data/historique.json`.
- `src/publish.py` : publie un post via l'API Instagram (connexion unifiée, sans page Facebook).
- `src/refresh_token.py` : renouvelle le jeton Instagram (valide 60 jours).
- `.github/workflows/publier.yml` : génère et publie lundi, mercredi et vendredi à 11 h (Montréal).
- `.github/workflows/renouveler-jeton.yml` : renouvelle le jeton le 1er et le 15 du mois.
- `samples/` : premier lot de 5 posts pour valider le style.

## Secrets GitHub à configurer

| Secret | Rôle |
|---|---|
| `ANTHROPIC_API_KEY` | Rédaction des posts avec Claude |
| `IG_ACCESS_TOKEN` | Jeton généré dans « API setup with Unified login » |
| `IG_USER_ID` | Identifiant du compte Instagram (affiché à côté du compte dans le tableau de bord Meta) |
| `GH_PAT` | Facultatif : seulement si le jeton expire (connexion Instagram classique, 60 jours) |

Le dépôt doit être public : Instagram télécharge l'image depuis une adresse publique (raw.githubusercontent.com). Aucune clé n'est stockée dans le code.

## Lancer en local

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # clé de la Console Claude
python src/generate.py
```

Prochaine étape : rapport hebdomadaire des vues et abonnés.
