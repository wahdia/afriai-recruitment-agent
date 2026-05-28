"""Definition des taches CrewAI."""

from crewai import Task, Agent


def build_extraction_task(agent: Agent, job_offer_text: str) -> Task:
    """Tache d'extraction des criteres depuis l'offre."""
    return Task(
        description=(
            "Analyse l'offre d'emploi suivante et extrais les criteres "
            "d'evaluation sous forme structuree JSON.\n\n"
            f"=== OFFRE ===\n{job_offer_text}\n=== FIN OFFRE ===\n\n"
            "Ta sortie DOIT etre un JSON valide avec les cles exactes :\n"
            "{\n"
            '  "poste": "intitule du poste",\n'
            '  "competences_techniques_requises": ["liste"],\n'
            '  "competences_techniques_appreciees": ["liste"],\n'
            '  "soft_skills": ["liste"],\n'
            '  "criteres_eliminatoires": ["liste de codes courts ex: github_required"],\n'
            '  "niveau_etudes_min": "string",\n'
            '  "indicateurs_motivation": ["liste de signaux positifs a chercher"]\n'
            "}\n"
            "Ne reponds QUE par le JSON, sans aucun texte autour."
        ),
        agent=agent,
        expected_output="Un objet JSON valide decrivant la grille d'evaluation.",
    )


def build_tech_evaluation_task(
    agent: Agent,
    candidate_text: str,
    job_criteria_json: str,
) -> Task:
    """Tache d'evaluation technique d'UN candidat."""
    return Task(
        description=(
            "Evalue les competences techniques du candidat ci-dessous "
            "par rapport aux criteres de l'offre.\n\n"
            f"=== CRITERES (JSON) ===\n{job_criteria_json}\n\n"
            f"=== CANDIDAT ===\n{candidate_text}\n=== FIN CANDIDAT ===\n\n"
            "Bareme detaille (total /40) :\n"
            "- Stack frontend maitrisee : /8\n"
            "- Stack backend maitrisee : /8\n"
            "- Bases de donnees & APIs REST : /6\n"
            "- Qualite GitHub et projets reels (pas tutos) : /10\n"
            "- Cloud/DevOps (Docker, deploiement, CI/CD) : /5\n"
            "- Notions IA/ML : /3\n\n"
            "Reponds UNIQUEMENT par un JSON valide :\n"
            "{\n"
            '  "score_technique": <nombre entre 0 et 40>,\n'
            '  "details": {"frontend": X, "backend": X, "db_api": X, "github": X, "cloud": X, "ia": X},\n'
            '  "points_forts": ["liste courte"],\n'
            '  "points_faibles": ["liste courte"]\n'
            "}"
        ),
        agent=agent,
        expected_output="JSON valide avec score_technique et details.",
    )


def build_soft_evaluation_task(
    agent: Agent,
    candidate_text: str,
    job_criteria_json: str,
) -> Task:
    """Tache d'evaluation soft skills d'UN candidat."""
    return Task(
        description=(
            "Evalue les soft skills et la motivation du candidat ci-dessous.\n\n"
            f"=== CRITERES (JSON) ===\n{job_criteria_json}\n\n"
            f"=== CANDIDAT ===\n{candidate_text}\n=== FIN CANDIDAT ===\n\n"
            "Bareme detaille (total /30) :\n"
            "- Qualite de la motivation (sincerite, alignement) : /10\n"
            "- Autonomie et prise d'initiative : /6\n"
            "- Esprit d'equipe et collaboration : /6\n"
            "- Curiosite technologique : /4\n"
            "- Clarte d'expression ecrite : /4\n\n"
            "Reponds UNIQUEMENT par un JSON valide :\n"
            "{\n"
            '  "score_soft": <nombre entre 0 et 30>,\n'
            '  "details": {"motivation": X, "autonomie": X, "equipe": X, "curiosite": X, "expression": X},\n'
            '  "commentaire": "1-2 phrases max"\n'
            "}"
        ),
        agent=agent,
        expected_output="JSON valide avec score_soft et details.",
    )


def build_final_decision_task(
    agent: Agent,
    candidate_summary: str,
) -> Task:
    """Tache de decision finale et justification."""
    return Task(
        description=(
            "Voici les evaluations technique et soft skills d'un candidat, "
            "ainsi que les criteres eliminatoires de l'offre.\n\n"
            f"{candidate_summary}\n\n"
            "Redige une justification synthetique de 2 a 3 phrases maximum, "
            "factuelle et actionnable, en francais.\n\n"
            "Reponds UNIQUEMENT par un JSON valide :\n"
            "{\n"
            '  "justification": "2-3 phrases max"\n'
            "}"
        ),
        agent=agent,
        expected_output="JSON valide avec la justification.",
    )
