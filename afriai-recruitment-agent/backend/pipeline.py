"""Pipeline complet : Excel + Word -> Excel score."""

from pathlib import Path
from typing import Callable, Optional
from loguru import logger

from .tools.file_readers import read_candidates_excel, read_job_offer_docx
from .tools.data_normalizer import normalize_candidates_df
from .tools.excel_exporter import export_results
from .agents.crew_orchestrator import evaluate_all_candidates
from .core.config import settings


def run_pipeline(
    excel_path: str,
    docx_path: str,
    top_n: int = 10,
    api_key: Optional[str] = None,
    output_filename: str = "candidats_scores.xlsx",
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> Path:
    """
    Execute le pipeline complet.

    Args:
        excel_path: chemin du fichier Excel d'entree.
        docx_path: chemin du fichier Word d'entree.
        top_n: nombre de candidats a retenir.
        api_key: cle Mistral (sinon .env).
        output_filename: nom du fichier de sortie.
        progress_callback: callback de progression.

    Returns:
        Path du fichier Excel genere.
    """
    logger.info(f"Demarrage pipeline. top_n={top_n}")

    df_raw = read_candidates_excel(excel_path)
    if len(df_raw) > settings.max_candidates:
        raise ValueError(
            f"Trop de candidatures ({len(df_raw)}). "
            f"Maximum autorise : {settings.max_candidates}."
        )
    df = normalize_candidates_df(df_raw)
    job_offer_text = read_job_offer_docx(docx_path)

    df_ranked = evaluate_all_candidates(
        df=df,
        job_offer_text=job_offer_text,
        api_key=api_key,
        progress_callback=progress_callback,
    )

    output_path = settings.output_dir / output_filename
    export_results(df_ranked, top_n=top_n, output_path=output_path)
    logger.info(f"Pipeline termine. Fichier : {output_path}")
    return output_path
