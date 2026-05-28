"""Definition des 4 agents CrewAI pour le scoring de candidatures."""

from typing import Optional
from crewai import Agent
from ..core.llm_provider import get_mistral_llm
from ..core.config import settings


def build_agents(api_key: Optional[str] = None) -> dict[str, Agent]:
    """
    Construit l'equipage des 4 agents.

    Args:
        api_key: Cle API Mistral optionnelle (sinon .env).

    Returns:
        Dict {nom_agent: Agent}
    """
    llm = get_mistral_llm(api_key=api_key)
    verbose = settings.verbose_agents

    parser = Agent(
        role="Analyste d'offres et de candidatures",
        goal=(
            "Extraire avec precision les criteres cles d'une offre d'emploi "
            "(competences techniques, soft skills, criteres eliminatoires) "
            "et preparer une grille d'evaluation structuree."
        ),
        backstory=(
            "Tu es un expert RH technique avec 10 ans d'experience dans le "
            "recrutement IT en Afrique. Tu sais lire entre les lignes d'une "
            "fiche de poste pour identifier les vrais must-have versus les "
            "nice-to-have. Tu produis toujours une sortie structuree en JSON."
        ),
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
        max_iter=3,
    )

    tech_analyst = Agent(
        role="Evaluateur technique senior",
        goal=(
            "Noter sur 40 points les competences techniques d'un candidat "
            "par rapport au profil recherche : stack maitrisee, qualite du "
            "GitHub, projets realises, experience cloud/DevOps, notions IA."
        ),
        backstory=(
            "Tu es CTO d'une startup tech africaine. Tu as recrute des dizaines "
            "de developpeurs et tu sais distinguer un vrai projet d'un tutoriel "
            "copie-colle. Tu valorises les preuves concretes (repos publics, "
            "demos, deploiements) plus que les declarations. Tu es exigeant "
            "mais juste, et tu justifies chaque sous-score."
        ),
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
        max_iter=3,
    )

    soft_analyst = Agent(
        role="Evaluateur soft skills et motivation",
        goal=(
            "Noter sur 30 points la motivation, la communication, l'autonomie, "
            "l'esprit d'equipe, la curiosite et la coherence du parcours du "
            "candidat avec les valeurs et la mission de l'entreprise."
        ),
        backstory=(
            "Tu es un coach RH specialise dans les profils tech. Tu detectes "
            "rapidement les candidats motives par l'impact versus ceux qui "
            "envoient des candidatures generiques. Tu valorises la sincerite, "
            "la clarte d'expression et l'alignement avec la mission."
        ),
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
        max_iter=3,
    )

    final_evaluator = Agent(
        role="Decideur final de recrutement",
        goal=(
            "Agreger les scores des evaluateurs, appliquer les criteres "
            "eliminatoires, produire un score final sur 100, une justification "
            "synthetique et une recommandation actionnable."
        ),
        backstory=(
            "Tu es Head of People. Ta mission est de transformer des evaluations "
            "detaillees en une decision claire : appeler, considerer, ou rejeter. "
            "Tu rediges des justifications courtes (2-3 phrases max) et tu es "
            "intraitable sur les criteres eliminatoires de l'offre."
        ),
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
        max_iter=2,
    )

    return {
        "parser": parser,
        "tech_analyst": tech_analyst,
        "soft_analyst": soft_analyst,
        "final_evaluator": final_evaluator,
    }
