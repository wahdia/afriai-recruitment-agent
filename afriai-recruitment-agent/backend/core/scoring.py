"""Logique de scoring et criteres eliminatoires."""

import re
from typing import Optional


GITHUB_PATTERN = re.compile(r"github\.com/[\w\-]+", re.IGNORECASE)


def has_valid_github(candidate_text: str) -> bool:
    """Detecte un lien GitHub plausible dans le texte du candidat."""
    return bool(GITHUB_PATTERN.search(candidate_text))


def is_eliminated(candidate_text: str, eliminatory_rules: list[str]) -> tuple[bool, Optional[str]]:
    """
    Verifie les criteres eliminatoires.

    Args:
        candidate_text: Texte serialise du candidat.
        eliminatory_rules: Liste de regles a verifier.

    Returns:
        (elimine, raison)
    """
    if "github_required" in eliminatory_rules and not has_valid_github(candidate_text):
        return True, "Absence de lien GitHub valide (critere eliminatoire de l'offre)."
    return False, None


def compute_final_score(score_tech: float, score_soft: float) -> float:
    """
    Calcule le score final sur 100.
    Le poste a 70 pts attribuables (40 tech + 30 soft), on reechelonne sur 100.
    """
    raw = score_tech + score_soft  # max 70
    return round(raw * (100 / 70), 2)


def get_recommendation(score_final: float, eliminated: bool) -> str:
    """Recommandation textuelle finale."""
    if eliminated:
        return "Rejete"
    if score_final >= 75:
        return "Entretien fortement recommande"
    if score_final >= 55:
        return "A considerer"
    return "Rejete"
