"""Tests basiques pour valider la structure du pipeline (sans appels LLM)."""

import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.tools.data_normalizer import (
    normalize_candidates_df,
    candidate_to_text,
    _clean_column_name,
)
from backend.core.scoring import (
    has_valid_github,
    is_eliminated,
    compute_final_score,
    get_recommendation,
)


def test_clean_column_name():
    assert _clean_column_name("  Nom  ") == "Nom"
    assert _clean_column_name("  Niveau  d'etudes   atteint  ") == "Niveau d'etudes atteint"


def test_normalize_df():
    df = pd.DataFrame({
        "  Nom  ": ["Alice", "Bob"],
        "Age  ": [25, None],
    })
    out = normalize_candidates_df(df)
    assert list(out.columns) == ["Nom", "Age"]
    assert out.iloc[1]["Age"] == ""


def test_candidate_to_text():
    row = pd.Series({"Nom": "Alice", "Age": "25", "Vide": ""})
    text = candidate_to_text(row)
    assert "Nom: Alice" in text
    assert "Age: 25" in text
    assert "Vide" not in text


def test_github_detection():
    assert has_valid_github("Voir https://github.com/alice/projet")
    assert has_valid_github("github.com/alice123/x")
    assert not has_valid_github("Pas de lien")
    assert not has_valid_github("https://gitlab.com/alice")


def test_elimination():
    text_no_gh = "Nom: Alice\nEmail: alice@x.com"
    text_with_gh = "GitHub: https://github.com/alice/repo"

    elim, _ = is_eliminated(text_no_gh, ["github_required"])
    assert elim is True

    elim, _ = is_eliminated(text_with_gh, ["github_required"])
    assert elim is False

    elim, _ = is_eliminated(text_no_gh, [])
    assert elim is False


def test_final_score():
    assert compute_final_score(40, 30) == 100.0
    assert compute_final_score(0, 0) == 0.0
    assert compute_final_score(20, 15) == 50.0


def test_recommendation():
    assert get_recommendation(80, False) == "Entretien fortement recommande"
    assert get_recommendation(60, False) == "A considerer"
    assert get_recommendation(40, False) == "Rejete"
    assert get_recommendation(90, True) == "Rejete"


if __name__ == "__main__":
    test_clean_column_name()
    test_normalize_df()
    test_candidate_to_text()
    test_github_detection()
    test_elimination()
    test_final_score()
    test_recommendation()
    print("Tous les tests sont passes")
