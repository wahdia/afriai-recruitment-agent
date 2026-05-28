# Guide de déploiement complet

## 1. Test local avec Gradio

```bash
python -m venv .venv
source .venv/bin/activate           # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Édite .env et ajoute MISTRAL_API_KEY
python -m gradio_app.app_gradio
```

L'application est accessible sur **http://localhost:7860**.

## 2. Déploiement Gradio sur Hugging Face Spaces

1. Crée un compte sur https://huggingface.co
2. **New Space** → SDK : **Gradio** → Hardware : CPU Basic (gratuit)
3. Push ce repo (sans `.env`).
4. Le fichier `app.py` à la racine sert de point d'entrée pour HF Spaces.
5. Dans **Settings → Variables and secrets**, ajoute :
   - `MISTRAL_API_KEY` = ta clé Mistral
   - `MISTRAL_MODEL` = `mistral-large-latest`
6. Le Space build automatiquement. URL publique disponible en quelques minutes.

## 3. Backend FastAPI sur Render

1. Compte sur https://render.com
2. **New → Web Service** → connecte ton repo GitHub
3. **Runtime** : Docker (utilise le `Dockerfile` fourni à la racine)
4. **Plan** : Free tier suffit pour démarrer
5. **Environment Variables** :
   - `MISTRAL_API_KEY` = ta clé
   - `MISTRAL_MODEL` = `mistral-large-latest`
6. Déploie → tu obtiens une URL `https://afriai-backend.onrender.com`

> **Alternative : Railway** — Procédure quasi identique : `railway init`, `railway up`, le Dockerfile est détecté automatiquement.

> **Note importante** : le free tier de Render met le service en veille après 15 min d'inactivité. Le premier appel après réveil prend 30-60 s. Pour un usage régulier, passe au plan Starter.

## 4. Frontend Next.js sur Vercel

```bash
cd frontend
npm install
npm run build      # vérifie que le build passe en local
```

1. Compte sur https://vercel.com
2. **Add New → Project** → importe le repo, **Root Directory = `frontend`**
3. **Framework Preset** : Next.js (détecté automatiquement)
4. **Environment Variables** :
   - `NEXT_PUBLIC_API_URL` = `https://afriai-backend.onrender.com` (l'URL Render)
5. **Deploy** → URL publique `https://afriai.vercel.app`

## 5. Sécurisation CORS

Une fois le frontend déployé, restreins le CORS du backend.

Dans `backend/api/main.py`, remplace :
```python
allow_origins=["*"]
```
par :
```python
allow_origins=[
    "https://afriai.vercel.app",
    "http://localhost:3000",
]
```
puis redéploie le backend.

## 6. Variables d'environnement — récapitulatif

| Variable              | Où                  | Valeur                                  |
|-----------------------|---------------------|------------------------------------------|
| `MISTRAL_API_KEY`     | Render + HF Spaces  | Ta clé Mistral                           |
| `MISTRAL_MODEL`       | Render + HF Spaces  | `mistral-large-latest`                   |
| `DEBUG`               | Render (optionnel)  | `False`                                  |
| `MAX_CANDIDATES`      | Render (optionnel)  | `500`                                    |
| `NEXT_PUBLIC_API_URL` | Vercel              | URL publique Render du backend           |

## 7. Récupérer une clé API Mistral

1. https://console.mistral.ai → inscription
2. **API Keys** → **Create new key**
3. Copie la clé (elle ne s'affiche qu'une seule fois)
4. Mistral offre des crédits gratuits pour débuter ; au-delà, facturation à l'usage.

## 8. Coûts estimés (Mistral Large)

Pour 100 candidatures analysées : ~0.50-1.00 USD selon la longueur des candidatures.
Pour 500 candidatures (limite haute du système) : ~2.50-5.00 USD.

Pour réduire les coûts : passe à `mistral-small-latest` dans `.env`.

## 9. Tests recommandés avant déploiement

```bash
# Test du pipeline en CLI (sans interface)
python -c "
from backend.pipeline import run_pipeline
out = run_pipeline(
    excel_path='chemin/vers/candidatures.xlsx',
    docx_path='chemin/vers/offre.docx',
    top_n=5,
)
print(f'Fichier généré : {out}')
"
```

## 10. Maintenance

- **Logs Render** : tableau de bord Render → Logs
- **Logs Vercel** : tableau de bord Vercel → Logs
- **Mise à jour des dépendances** : `pip install -r requirements.txt --upgrade`
- **Nettoyage des fichiers de sortie** : `rm -rf outputs/*` (à automatiser via cron sur Render).
