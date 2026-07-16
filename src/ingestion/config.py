from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
MANIFEST_DIR = DATA_DIR / "manifest"
METADATA_DIR = DATA_DIR / "metadata"

RAW_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)

MANIFEST_URL = (
    "https://storage.googleapis.com/"
    "finngen-public-data-r12/summary_stats/"
    "finngen_R12_manifest.tsv"
)

MANIFEST_FILE = MANIFEST_DIR / "finngen_R12_manifest.tsv"

# Replace these after inspecting the manifest
TARGET_PHENOTYPES = [
    "type 2 diabetes",
    "asthma",
    "coronary",
    "hypertension",
    "depression",
    "breast",
    "alzheimer",
    "rheumatoid",
]