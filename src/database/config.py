from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Optional runtime settings
OPENAI_API_KEY = None

DB_DIR = PROJECT_ROOT / "database"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "finngen.db"