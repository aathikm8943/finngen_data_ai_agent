"""
GWAS Processing Pipeline

Responsibilities
----------------
1. Read compressed FinnGen GWAS files
2. Keep only required columns
3. Rename columns to a common schema
4. Add derived columns
5. Save analytics-ready Parquet files
"""

from pathlib import Path
import polars as pl
from tqdm import tqdm

from config import RAW_DIR, PROCESSED_DIR, COLUMN_MAPPING


# ------------------------------------------------------------------
# Process one GWAS file
# ------------------------------------------------------------------

def process_file(file_path: Path):

    print(f"\nProcessing {file_path.name}")

    # --------------------------------------------------------------
    # Read compressed TSV directly.
    # Polars automatically handles .gz files.
    # --------------------------------------------------------------

    df = pl.read_csv(
        file_path,
        separator="\t",
        infer_schema_length=1000,
        null_values=["NA", ""],
    )

    # --------------------------------------------------------------
    # Rename columns to a standard schema.
    # Ignore mappings for columns that don't exist.
    # --------------------------------------------------------------

    rename_dict = {
        old: new
        for old, new in COLUMN_MAPPING.items()
        if old in df.columns
    }

    df = df.rename(rename_dict)

    # --------------------------------------------------------------
    # Keep only the columns we actually need.
    # This reduces memory and simplifies downstream processing.
    # --------------------------------------------------------------

    required_columns = [
        "chromosome",
        "position",
        "rsid",
        "reference_allele",
        "alternate_allele",
        "nearest_gene",
        "beta",
        "standard_error",
        "p_value",
        "allele_frequency",
    ]

    existing = [
        col
        for col in required_columns
        if col in df.columns
    ]

    df = df.select(existing)

    # --------------------------------------------------------------
    # Add phenotype name.
    # We derive it from the filename.
    # --------------------------------------------------------------

    phenotype = file_path.stem.replace(".gz", "")

    df = df.with_columns(
        pl.lit(phenotype).alias("phenotype")
    )

    # --------------------------------------------------------------
    # Create useful derived columns.
    # These make downstream analysis much easier.
    # --------------------------------------------------------------

    df = df.with_columns(

        # Positive beta -> increases effect
        # Negative beta -> decreases effect

        pl.when(pl.col("beta") > 0)
        .then(pl.lit("positive"))
        .otherwise(pl.lit("negative"))
        .alias("effect_direction"),

        # Genome-wide significance

        (pl.col("p_value") < 5e-8)
        .alias("is_significant"),

        # Better sorting / plotting

        (-pl.col("p_value").log10())
        .alias("neg_log10_p"),
    )

    # --------------------------------------------------------------
    # Keep only statistically significant variants.
    #
    # This dramatically reduces dataset size while preserving
    # meaningful variants.
    # --------------------------------------------------------------

    df = df.filter(
        pl.col("is_significant")
    )

    # --------------------------------------------------------------
    # Sort by significance.
    # Smallest p-value = strongest association.
    # --------------------------------------------------------------

    df = df.sort("p_value")

    # --------------------------------------------------------------
    # Save as Parquet.
    # --------------------------------------------------------------

    output = (
        PROCESSED_DIR /
        f"{phenotype}.parquet"
    )

    df.write_parquet(output)

    print(f"Saved {len(df):,} rows -> {output.name}")


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------

def main():

    files = sorted(
        RAW_DIR.glob("*.gz")
    )

    print(f"Found {len(files)} phenotype files.\n")

    for file in tqdm(files):
        process_file(file)

    print("\nProcessing completed.")


if __name__ == "__main__":
    main()