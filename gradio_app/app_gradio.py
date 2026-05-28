"""Interface Gradio v1 - AfriAI Recruitment Agent."""

import sys
from pathlib import Path
import gradio as gr
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.pipeline import run_pipeline
from backend.core.config import settings
from gradio_app.theme import afriai_theme


CSS = """
.gradio-container { max-width: 1100px !important; margin: auto; }
#header {
    background: linear-gradient(135deg, #1E0A8C 0%, #3712B8 100%);
    color: white; padding: 30px; border-radius: 16px; margin-bottom: 20px;
    text-align: center;
}
#header h1 { color: white !important; margin: 0; font-size: 2rem; }
#header p { color: #E0DCFE; margin-top: 8px; font-style: italic; }
.step-box { border-left: 4px solid #1E0A8C; padding-left: 12px; }
footer { text-align: center; color: #555; padding-top: 20px; font-size: 0.9rem; }
"""


HEADER_HTML = """
<div id="header">
    <h1>AfriAI Recruitment Agent</h1>
    <p>Tri intelligent de candidatures par IA multi-agents</p>
</div>
"""


def analyze_handler(
    excel_file,
    docx_file,
    top_n: int,
    api_key: str,
    progress=gr.Progress(track_tqdm=False),
):
    """Handler principal de l'analyse."""
    if excel_file is None or docx_file is None:
        raise gr.Error("Merci de fournir les deux fichiers (Excel + Word).")

    def cb(current, total, message):
        if total > 0:
            progress(current / total, desc=message)

    output_path = run_pipeline(
        excel_path=excel_file.name,
        docx_path=docx_file.name,
        top_n=int(top_n),
        api_key=api_key.strip() or None,
        output_filename="afriai_resultats.xlsx",
        progress_callback=cb,
    )

    df = pd.read_excel(output_path, sheet_name="Top Candidats")
    preview_cols = [
        c for c in [
            "Rang", "Nom et Prenoms", "Nom et Prénoms", "Email Address",
            "Score_Technique", "Score_SoftSkills", "Score_Final",
            "Recommandation", "Justification",
        ] if c in df.columns
    ]
    df_preview = df[preview_cols].head(min(int(top_n), 15))
    return df_preview, str(output_path)


def build_ui() -> gr.Blocks:
    with gr.Blocks(theme=afriai_theme, css=CSS, title="AfriAI Recruitment Agent") as demo:
        gr.HTML(HEADER_HTML)

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### Etape 1 - Upload", elem_classes="step-box")
                excel_input = gr.File(
                    label="Fichier Excel des candidatures (.xlsx)",
                    file_types=[".xlsx"],
                )
                docx_input = gr.File(
                    label="Fichier Word de l'offre (.docx)",
                    file_types=[".docx"],
                )

                gr.Markdown("### Etape 2 - Configurer", elem_classes="step-box")
                top_n_input = gr.Slider(
                    minimum=1, maximum=50, value=settings.default_top_n, step=1,
                    label="Nombre de candidats a retenir (Top N)",
                )
                api_key_input = gr.Textbox(
                    label="Cle API Mistral (optionnel)",
                    type="password",
                    placeholder="Laisser vide pour utiliser celle du .env",
                )

                analyze_btn = gr.Button(
                    "Etape 3 - Lancer l'analyse",
                    variant="primary", size="lg",
                )

            with gr.Column(scale=2):
                gr.Markdown("### Etape 4 - Resultats & Telechargement", elem_classes="step-box")
                preview_table = gr.Dataframe(
                    label="Apercu du Top N",
                    interactive=False,
                    wrap=True,
                )
                download_file = gr.File(
                    label="Telecharger le fichier Excel complet",
                    interactive=False,
                )

        gr.HTML(
            "<footer>(c) AfriAI Solutions - Dakar, Senegal - "
            "Propulse par CrewAI + Mistral</footer>"
        )

        analyze_btn.click(
            fn=analyze_handler,
            inputs=[excel_input, docx_input, top_n_input, api_key_input],
            outputs=[preview_table, download_file],
        )

    return demo


if __name__ == "__main__":
    app = build_ui()
    # app.queue(max_size=10).launch(server_name="0.0.0.0", server_port=7860)
    app.queue(max_size=10).launch()
