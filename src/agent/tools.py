from typing import List, Optional

from langchain_core.tools import tool

from database.analytics import FinnGenAnalytics

# ---------------------------------------------------------------------
# Single Analytics Instance
# ---------------------------------------------------------------------

analytics = FinnGenAnalytics()

# ---------------------------------------------------------------------
# Phenotypes
# ---------------------------------------------------------------------

@tool
def list_phenotypes() -> List[str]:
    """
    List all available phenotypes in the FinnGen dataset.
    """
    df = analytics.list_phenotypes()
    return df["phenotype"].tolist()


# ---------------------------------------------------------------------
# Top Variants
# ---------------------------------------------------------------------
@tool
def top_variants(
    phenotype: str,
    limit: int = 10
):
    """
    Return the top significant variants for a phenotype.

    Args:
        phenotype: Disease / phenotype name.
        limit: Number of variants.
    """
    result = analytics.top_variants(
        phenotype=phenotype,
        limit=limit
    )

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Gene Search
# ---------------------------------------------------------------------

@tool
def search_gene(
    gene: str
):
    """
    Search all phenotype associations for a gene.
    """
    result = analytics.search_gene(gene)

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Compare Phenotypes
# ---------------------------------------------------------------------

@tool
def compare_phenotypes(
    phenotype1: str,
    phenotype2: str
):
    """
    Compare two phenotypes.
    """
    result = analytics.compare_phenotypes(
        phenotype1,
        phenotype2
    )

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Shared Genes
# ---------------------------------------------------------------------

@tool
def shared_genes(
    phenotype1: Optional[str] = None,
    phenotype2: Optional[str] = None
):
    """
    Return genes common between two phenotypes, or overall shared genes if none are provided.
    """
    result = analytics.shared_genes(
        phenotype1,
        phenotype2
    )

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Top Genes
# ---------------------------------------------------------------------

@tool
def top_genes(
    phenotype: Optional[str] = None,
    limit: int = 20
):
    """
    Return top genes associated with a phenotype, or overall if no phenotype is provided.
    """
    result = analytics.top_genes(
        phenotype=phenotype,
        limit=limit
    )

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Strongest Effects
# ---------------------------------------------------------------------

@tool
def strongest_effects(
    limit: int = 20
):
    """
    Return variants with the strongest effect sizes.
    """
    result = analytics.strongest_effects(limit)

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Chromosome Summary
# ---------------------------------------------------------------------

@tool
def chromosome_summary():
    """
    Return chromosome-level statistics.
    """
    result = analytics.chromosome_summary()

    return result.to_dict(orient="records")


# ---------------------------------------------------------------------
# Dataset Statistics
# ---------------------------------------------------------------------

@tool
def dataset_statistics():
    """
    Return high-level dataset statistics.
    """
    result = analytics.dataset_statistics()

    if hasattr(result, "to_dict"):
        return result.to_dict(orient="records")

    return result


# ---------------------------------------------------------------------
# Phenotype Summary
# ---------------------------------------------------------------------

@tool
def phenotype_summary(
    phenotype: str
):
    """
    Return summary statistics for a phenotype.
    """
    result = analytics.phenotype_summary(phenotype)

    return result


# ---------------------------------------------------------------------
# Gene Profile
# ---------------------------------------------------------------------

@tool
def gene_profile(
    gene: str
):
    """
    Return a complete profile of a gene.
    """
    result = analytics.gene_profile(gene)

    return result


# ---------------------------------------------------------------------
# Tool Registry
# ---------------------------------------------------------------------

TOOLS = [
    list_phenotypes,
    top_variants,
    search_gene,
    compare_phenotypes,
    shared_genes,
    top_genes,
    strongest_effects,
    chromosome_summary,
    dataset_statistics,
    phenotype_summary,
    gene_profile,
]

TOOL_MAP = {
    tool.name: tool
    for tool in TOOLS
}