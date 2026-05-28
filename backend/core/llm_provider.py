"""Wrapper Mistral pour CrewAI."""

from typing import Optional
from crewai import LLM
from .config import settings


def get_mistral_llm(api_key: Optional[str] = None, model: Optional[str] = None) -> LLM:
    """
    Retourne une instance LLM Mistral configuree pour CrewAI.

    Args:
        api_key: Cle API Mistral (sinon fallback sur .env).
        model: Nom du modele (sinon fallback sur .env).

    Returns:
        Instance LLM prete a etre assignee a un Agent CrewAI.
    """
    key = api_key or settings.mistral_api_key
    mdl = model or settings.mistral_model

    if not key:
        raise ValueError(
            "Aucune cle API Mistral fournie. "
            "Renseigne MISTRAL_API_KEY dans .env ou via l'interface."
        )

    return LLM(
        model=f"mistral/{mdl}",
        api_key=key,
        temperature=0.2,
        max_tokens=2000,
    )
