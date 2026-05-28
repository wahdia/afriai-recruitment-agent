"""Point d'entree racine pour Hugging Face Spaces."""

from gradio_app.app_gradio import build_ui

if __name__ == "__main__":
    app = build_ui()
    app.queue(max_size=10).launch()
