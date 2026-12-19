# Cenne par cenne : posts Instagram automatiques

Génère et publie automatiquement des posts de finance personnelle (Québec) pour @cenne.par.cenne, 3 fois par semaine.

- `src/render.py` : crée l'image 1080 x 1350 (vert sapin, crème, doré).
- `src/generate.py` : rédige un post avec l'API Claude, crée l'image, met à jour `data/historique.json`.
- `samples/` : premier lot de 5 posts pour valider le style.

## Lancer en local

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # clé de la Console Claude
python src/generate.py
```

Prochaines étapes : publication automatique via l'API Instagram (GitHub Actions) et rapport hebdomadaire.
