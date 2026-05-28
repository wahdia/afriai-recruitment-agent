"""Configuration centralisee du projet AfriAI Recruitment Agent."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration applicative chargee depuis .env."""

    # --- Mistral ---
    mistral_api_key: str = ""
    mistral_model: str = "mistral-large-latest"

    # --- Comportement ---
    debug: bool = False
    verbose_agents: bool = True

    # --- Limites ---
    max_candidates: int = 500
    default_top_n: int = 10

    # --- API ---
    backend_url: str = "http://localhost:8000"

    # --- Chemins ---
    project_root: Path = Path(__file__).resolve().parent.parent.parent
    output_dir: Path = project_root / "outputs"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def ensure_dirs(self) -> None:
        """S'assure que les repertoires de sortie existent."""
        self.output_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_dirs()
