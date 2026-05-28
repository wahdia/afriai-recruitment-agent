"""Lecteurs de fichiers : Excel (candidatures) et Word (offre)."""

from pathlib import Path
from typing import Union
import pandas as pd
from docx import Document


def read_candidates_excel(path: Union[str, Path]) -> pd.DataFrame:
    """
    Charge le fichier Excel issu du formulaire Google Forms.

    Args:
        path: Chemin du fichier .xlsx.

    Returns:
        DataFrame brut (sera normalise ensuite).

    Raises:
        FileNotFoundError: Si le fichier n'existe pas.
        ValueError: Si le fichier est vide ou illisible.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    try:
        df = pd.read_excel(path, engine="openpyxl")
    except Exception as e:
        raise ValueError(f"Impossible de lire l'Excel : {e}") from e

    if df.empty:
        raise ValueError("Le fichier Excel ne contient aucune candidature.")
    return df


def read_job_offer_docx(path: Union[str, Path]) -> str:
    """
    Extrait le texte integral d'un fichier Word decrivant l'offre.

    Args:
        path: Chemin du fichier .docx.

    Returns:
        Texte concatene (paragraphes + tables).
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    doc = Document(path)
    parts: list[str] = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells if cell.text.strip()
            )
            if row_text:
                parts.append(row_text)

    full_text = "\n".join(parts)
    if not full_text.strip():
        raise ValueError("Le fichier Word semble vide.")
    return full_text
