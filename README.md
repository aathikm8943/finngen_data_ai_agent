# Data Ingestion

## Overview

The first stage of the FinnGen AI Agent project is responsible for discovering and downloading the required GWAS summary statistics from the public FinnGen R12 release.

Rather than downloading the complete FinnGen dataset, the ingestion pipeline is scoped to a small set of well-known disease phenotypes. This significantly reduces processing time while providing sufficient data for downstream ETL, analytics, and AI agent demonstrations.

---

## Data Source

**Dataset:** FinnGen Release 12 (R12)

FinnGen is a large-scale public genomics project combining Finnish biobank samples with national health registry data to produce genome-wide association study (GWAS) summary statistics.

This project uses the publicly available R12 release because it does not require manual approval and is suitable for engineering demonstrations.

---

## Selected Phenotypes

The following disease phenotypes were selected because they are widely recognized and provide diverse examples for cross-phenotype analysis.

| Disease | Status |
|----------|--------|
| Type 2 Diabetes | Downloaded |
| Coronary Artery Disease | Downloaded |
| Asthma | Downloaded |
| Hypertension | Downloaded |
| Depression | Downloaded |
| Alzheimer's Disease | Downloaded |
| Breast Cancer | Downloaded |
| Rheumatoid Arthritis | Downloaded |
| *(Additional phenotypes as required)* | Downloaded |

---

## Directory Structure

```
data/
├── manifest/
│   └── finngen_R12_manifest.tsv
│
├── raw/
│   ├── phenotype_1.tsv.gz
│   ├── phenotype_2.tsv.gz
│   ├── ...
│
└── metadata/
    └── downloaded_files.csv
```

---

## Ingestion Workflow

```
FinnGen Manifest
        │
        ▼
Download Manifest
        │
        ▼
Search Selected Phenotypes
        │
        ▼
Extract Download URLs
        │
        ▼
Download GWAS Summary Statistics
        │
        ▼
Store Metadata
```

---

## Pipeline Responsibilities

The ingestion layer is intentionally lightweight and performs only the following tasks:

- Download the FinnGen R12 manifest
- Identify the selected disease phenotypes
- Download the corresponding GWAS summary statistic files
- Save download metadata
- Organize files into a consistent project structure

No parsing, filtering, transformation, or database loading is performed at this stage.

---

## Output

After successful execution, the project contains:

- FinnGen manifest
- Raw GWAS summary statistic files
- Download metadata
- Organized directory structure for downstream processing

These files serve as the input for the ETL pipeline implemented in the next stage.

---

## Next Stage

The next phase of the project focuses on data processing:

- Read compressed GWAS files
- Validate schema
- Clean and normalize columns
- Filter significant variants
- Build the analytical dataset
- Load processed data into DuckDB

The ingestion layer remains unchanged once the required phenotype files have been downloaded.