---
title: Afriai Recruitment Agent
emoji: 👀
colorFrom: indigo
colorTo: purple
sdk: gradio
sdk_version: 6.14.0
python_version: '3.13'
app_file: app.py
pinned: false
license: mit
---


# AfriAI Recruitment Agent

Système multi-agents IA pour trier automatiquement les candidatures reçues
sur les formulaires Google Forms d'AfriAI Solutions.

![AfriAI Solutions](assets/logo.png)

> *Transform data into solutions*

## Stack technique

- **CrewAI** — orchestration multi-agents (4 agents spécialisés)
- **Mistral AI** — LLM (`mistral-large-latest`)
- **Gradio** — interface v1 (MVP, déployable sur Hugging Face Spaces)
- **Next.js + FastAPI** — interface v2 (production, déployée sur Vercel + Render)

## Les 4 agents

1. **Parser** — extrait les critères de l'offre depuis le fichier Word
2. **Analyste technique** — note les compétences techniques sur 40
3. **Analyste soft skills & motivation** — note la motivation sur 30
4. **Décideur final** — agrège, applique les critères éliminatoires, justifie

## Démarrage rapide (Gradio en local)

```bash
git clone <ce-repo>
cd afriai-recruitment-agent

# Environnement Python
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# Configuration
cp .env.example .env
# Édite .env et renseigne MISTRAL_API_KEY (récupérable sur https://console.mistral.ai)

# Lancement
python -m gradio_app.app_gradio
```

Ouvre **http://localhost:7860**, charge ton Excel + Word, clique sur **Lancer l'analyse**.