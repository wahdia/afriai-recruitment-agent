"""Orchestration de l'equipage CrewAI pour traiter toutes les candidatures."""

import json
import re
from typing import Callable, Optional
import pandas as pd
from crewai import Crew, Process
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from .definitions import build_agents
from .tasks import (
    build_extraction_task,
    build_tech_evaluation_task,
    build_soft_evaluation_task,
    build_final_decision_task,
)
from ..tools.data_normalizer import candidate_to_text
from ..core.scoring import is_eliminated, compute_final_score, get_recommendation


def _extract_json(text: str) -> dict:
    """
    Extrait le premier objet JSON valide d'une chaine (robuste aux backticks).

    Raises:
        ValueError: si aucun JSON valide trouve.
    """
    text = text.strip()
    # Retirer les eventuels fenced code blocks
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON invalide dans la reponse de l'agent : {e}") from e

    raise ValueError(f"Aucun JSON detecte dans la reponse : {text[:200]}")


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=8))
def _run_single_task_crew(agent, task) -> str:
    """Execute une mini-crew d'une seule tache avec retry."""
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )
    result = crew.kickoff()
    return str(result)


def extract_job_criteria(job_offer_text: str, api_key: Optional[str] = None) -> dict:
    """Premiere etape : extraction des criteres depuis l'offre Word."""
    agents = build_agents(api_key=api_key)
    task = build_extraction_task(agents["parser"], job_offer_text)
    raw = _run_single_task_crew(agents["parser"], task)
    return _extract_json(raw)


def evaluate_single_candidate(
    candidate_row: pd.Series,
    job_criteria: dict,
    api_key: Optional[str] = None,
) -> dict:
    """
    Evalue UN candidat avec les 3 agents (tech, soft, final).

    Returns:
        Dict avec Score_Technique, Score_SoftSkills, Score_Final,
        Justification, Recommandation.
    """
    agents = build_agents(api_key=api_key)
    cand_text = candidate_to_text(candidate_row)
    job_criteria_json = json.dumps(job_criteria, ensure_ascii=False)
    elim_rules = job_criteria.get("criteres_eliminatoires", [])

    # --- Critere eliminatoire d'abord (economise des appels LLM) ---
    eliminated, reason = is_eliminated(cand_text, elim_rules)

    if eliminated:
        return {
            "Score_Technique": 0,
            "Score_SoftSkills": 0,
            "Score_Final": 0,
            "Justification": reason or "Critere eliminatoire non satisfait.",
            "Recommandation": "Rejete",
        }

    # --- Evaluation technique ---
    try:
        tech_raw = _run_single_task_crew(
            agents["tech_analyst"],
            build_tech_evaluation_task(agents["tech_analyst"], cand_text, job_criteria_json),
        )
        tech_json = _extract_json(tech_raw)
        score_tech = float(tech_json.get("score_technique", 0))
        score_tech = max(0, min(40, score_tech))
    except Exception as e:
        logger.warning(f"Evaluation tech echouee : {e}")
        score_tech = 0
        tech_json = {"points_forts": [], "points_faibles": ["Erreur evaluation tech"]}

    # --- Evaluation soft ---
    try:
        soft_raw = _run_single_task_crew(
            agents["soft_analyst"],
            build_soft_evaluation_task(agents["soft_analyst"], cand_text, job_criteria_json),
        )
        soft_json = _extract_json(soft_raw)
        score_soft = float(soft_json.get("score_soft", 0))
        score_soft = max(0, min(30, score_soft))
    except Exception as e:
        logger.warning(f"Evaluation soft echouee : {e}")
        score_soft = 0
        soft_json = {"commentaire": "Erreur evaluation soft"}

    # --- Decision finale ---
    summary = (
        f"Score technique : {score_tech}/40\n"
        f"Points forts tech : {tech_json.get('points_forts', [])}\n"
        f"Points faibles tech : {tech_json.get('points_faibles', [])}\n"
        f"Score soft : {score_soft}/30\n"
        f"Commentaire soft : {soft_json.get('commentaire', '')}"
    )

    try:
        final_raw = _run_single_task_crew(
            agents["final_evaluator"],
            build_final_decision_task(agents["final_evaluator"], summary),
        )
        final_json = _extract_json(final_raw)
        justification = final_json.get("justification", "Evaluation automatique.")
    except Exception as e:
        logger.warning(f"Decision finale echouee : {e}")
        justification = "Justification non generee (erreur LLM)."

    score_final = compute_final_score(score_tech, score_soft)
    recommandation = get_recommendation(score_final, eliminated=False)

    return {
        "Score_Technique": round(score_tech, 1),
        "Score_SoftSkills": round(score_soft, 1),
        "Score_Final": score_final,
        "Justification": justification,
        "Recommandation": recommandation,
    }


def evaluate_all_candidates(
    df: pd.DataFrame,
    job_offer_text: str,
    api_key: Optional[str] = None,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> pd.DataFrame:
    """
    Evalue tous les candidats et retourne un DataFrame trie par score.
    """
    if progress_callback:
        progress_callback(0, len(df), "Extraction des criteres de l'offre...")

    job_criteria = extract_job_criteria(job_offer_text, api_key=api_key)
    logger.info(f"Criteres extraits : {job_criteria}")

    results = []
    total = len(df)
    for idx, (_, row) in enumerate(df.iterrows(), start=1):
        if progress_callback:
            name = row.get("Nom et Prenoms", row.get("Nom et Prénoms", f"Candidat {idx}"))
            progress_callback(idx, total, f"Analyse de {name} ({idx}/{total})...")

        try:
            scores = evaluate_single_candidate(row, job_criteria, api_key=api_key)
        except Exception as e:
            logger.error(f"Erreur candidat {idx} : {e}")
            scores = {
                "Score_Technique": 0,
                "Score_SoftSkills": 0,
                "Score_Final": 0,
                "Justification": f"Erreur d'evaluation : {e}",
                "Recommandation": "Rejete",
            }
        results.append(scores)

    df_scores = pd.DataFrame(results)
    df_out = pd.concat([df.reset_index(drop=True), df_scores], axis=1)
    df_out = df_out.sort_values("Score_Final", ascending=False).reset_index(drop=True)
    return df_out
