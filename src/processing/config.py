from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------
# Mapping from FinnGen column names -> Standard column names
#
# NOTE:
# Adjust this dictionary after inspecting your downloaded files.
# Some phenotype files may have slightly different column names.
# ------------------------------------------------------------------

COLUMN_MAPPING = {
    "#chrom": "chromosome",
    "chrom": "chromosome",
    "pos": "position",
    "rsids": "rsid",
    "ref": "reference_allele",
    "alt": "alternate_allele",
    "nearest_genes": "nearest_gene",
    "beta": "beta",
    "sebeta": "standard_error",
    "pval": "p_value",
    "af_alt": "allele_frequency",
}
