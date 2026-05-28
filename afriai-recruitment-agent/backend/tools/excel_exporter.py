"""Export des resultats en fichier Excel multi-onglets."""

from pathlib import Path
from typing import Union
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


AFRIAI_BLUE = "1E0A8C"


def export_results(
    df_ranked: pd.DataFrame,
    top_n: int,
    output_path: Union[str, Path],
) -> Path:
    """
    Exporte les candidats scores dans un Excel a trois onglets.

    Args:
        df_ranked: DataFrame avec colonnes de score + tri decroissant.
        top_n: Nombre de candidats a retenir dans l'onglet Top.
        output_path: Chemin du fichier Excel a creer.

    Returns:
        Chemin du fichier cree.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df_top = df_ranked.head(top_n).copy()
    df_top.insert(0, "Rang", range(1, len(df_top) + 1))

    # --- Statistiques ---
    stats = {
        "Metrique": [
            "Nombre total de candidatures",
            "Nombre de candidats retenus (Top N)",
            "Score Final moyen",
            "Score Final median",
            "Score Final maximum",
            "Score Final minimum",
            "Score Technique moyen",
            "Score SoftSkills moyen",
            "Nb 'Entretien fortement recommande'",
            "Nb 'A considerer'",
            "Nb 'Rejete'",
        ],
        "Valeur": [
            len(df_ranked),
            len(df_top),
            round(df_ranked["Score_Final"].mean(), 2),
            round(df_ranked["Score_Final"].median(), 2),
            df_ranked["Score_Final"].max(),
            df_ranked["Score_Final"].min(),
            round(df_ranked["Score_Technique"].mean(), 2),
            round(df_ranked["Score_SoftSkills"].mean(), 2),
            int((df_ranked["Recommandation"] == "Entretien fortement recommande").sum()),
            int((df_ranked["Recommandation"] == "A considerer").sum()),
            int((df_ranked["Recommandation"] == "Rejete").sum()),
        ],
    }
    df_stats = pd.DataFrame(stats)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        df_top.to_excel(writer, index=False, sheet_name="Top Candidats")
        df_stats.to_excel(writer, index=False, sheet_name="Statistiques")
        df_ranked.to_excel(writer, index=False, sheet_name="Tous les candidats")
        _style_workbook(writer)

    return output_path


def _style_workbook(writer: pd.ExcelWriter) -> None:
    """Applique un style coherent avec la charte AfriAI."""
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill("solid", fgColor=AFRIAI_BLUE)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for sheet_name in writer.sheets:
        ws = writer.sheets[sheet_name]
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center

        for col_idx, col_cells in enumerate(ws.columns, start=1):
            max_len = 12
            for cell in col_cells:
                if cell.value is not None:
                    max_len = max(max_len, min(50, len(str(cell.value))))
            ws.column_dimensions[get_column_letter(col_idx)].width = max_len + 2

        ws.freeze_panes = "A2"
