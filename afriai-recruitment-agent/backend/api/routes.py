"""Routes API : upload + analyse + download."""

import uuid
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from loguru import logger

from ..pipeline import run_pipeline
from ..core.config import settings


router = APIRouter()
TMP_DIR = settings.project_root / "tmp_uploads"
TMP_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/analyze")
async def analyze(
    excel: UploadFile = File(...),
    docx: UploadFile = File(...),
    top_n: int = Form(10),
    api_key: Optional[str] = Form(None),
):
    """Recoit les fichiers, lance le pipeline, renvoie un job_id."""
    job_id = str(uuid.uuid4())[:8]
    excel_path = TMP_DIR / f"{job_id}_candidates.xlsx"
    docx_path = TMP_DIR / f"{job_id}_offer.docx"

    try:
        excel_path.write_bytes(await excel.read())
        docx_path.write_bytes(await docx.read())
    except Exception as e:
        raise HTTPException(500, f"Erreur upload : {e}")

    try:
        output_path = run_pipeline(
            excel_path=str(excel_path),
            docx_path=str(docx_path),
            top_n=top_n,
            api_key=api_key or None,
            output_filename=f"{job_id}_results.xlsx",
        )
    except Exception as e:
        logger.exception("Erreur pipeline")
        raise HTTPException(500, f"Erreur d'analyse : {e}")
    finally:
        excel_path.unlink(missing_ok=True)
        docx_path.unlink(missing_ok=True)

    return {
        "job_id": job_id,
        "output_filename": output_path.name,
        "download_url": f"/api/download/{output_path.name}",
    }


@router.get("/download/{filename}")
def download(filename: str):
    """Telecharge un fichier de resultats."""
    path = settings.output_dir / filename
    if not path.exists():
        raise HTTPException(404, "Fichier introuvable.")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename,
    )
