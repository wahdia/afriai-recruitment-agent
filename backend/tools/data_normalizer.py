"""Normalisation des donnees : nettoyage colonnes, valeurs manquantes."""

import re
import pandas as pd


def _clean_column_name(name: str) -> str:
    """Strip + ecrasement des espaces multiples internes."""
    cleaned = re.sub(r"\s+", " ", str(name)).strip()
    return cleaned


def normalize_candidates_df(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalise le DataFrame des candidatures :
    - Nettoie les noms de colonnes (espaces, doublons).
    - Comble les NaN par chaine vide pour faciliter le LLM.
    - Convertit toutes les valeurs en str pour la serialisation.

    Args:
        df: DataFrame brut issu de read_candidates_excel.

    Returns:
        DataFrame nettoye pret a etre consomme par les agents.
    """
    df = df.copy()
    df.columns = [_clean_column_name(c) for c in df.columns]

    # Dedoublonnage de colonnes
    seen: dict[str, int] = {}
    new_cols: list[str] = []
    for c in df.columns:
        if c in seen:
            seen[c] += 1
            new_cols.append(f"{c}_{seen[c]}")
        else:
            seen[c] = 0
            new_cols.append(c)
    df.columns = new_cols

    df = df.fillna("")
    df = df.astype(str)
    return df


def candidate_to_text(row: pd.Series) -> str:
    """
    Serialise une ligne candidat en texte lisible pour un LLM.

    Args:
        row: Une ligne du DataFrame.

    Returns:
        Chaine formatee "Champ: Valeur" par ligne.
    """
    lines = []
    for col, val in row.items():
        val_str = str(val).strip()
        if val_str and val_str.lower() != "nan":
            lines.append(f"- {col}: {val_str}")
    return "\n".join(lines)
