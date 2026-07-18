import re
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel

from agent.prompts import ROUTER_PROMPT


TOOL_ALIASES = {
    "list phenotypes": "list_phenotypes",
    "list phenotype": "list_phenotypes",
    "phenotype summary": "phenotype_summary",
    "top variants": "top_variants",
    "top variant": "top_variants",
    "top genes": "top_genes",
    "gene search": "search_gene",
    "search gene": "search_gene",
    "gene profile": "gene_profile",
    "compare phenotypes": "compare_phenotypes",
    "shared genes": "shared_genes",
    "strongest effects": "strongest_effects",
    "chromosome summary": "chromosome_summary",
    "dataset statistics": "dataset_statistics",
}


def normalize_tool_name(question: str) -> Optional[str]:
    text = question.lower().strip()
    if not text:
        return None

    for alias, tool_name in TOOL_ALIASES.items():
        if alias in text:
            return tool_name

    cleaned = re.sub(r"[^a-z0-9]+", " ", text).strip()
    tokens = cleaned.split()

    if not tokens:
        return None

    if "top" in tokens and "genes" in tokens:
        return "top_genes"
    if "compare" in tokens and "phenotype" in tokens:
        return "compare_phenotypes"
    if "dataset" in tokens and "statistics" in tokens:
        return "dataset_statistics"
    if "chromosome" in tokens:
        return "chromosome_summary"
    if "strongest" in tokens and "effects" in tokens:
        return "strongest_effects"
    if "shared" in tokens and "genes" in tokens:
        return "shared_genes"
    if "phenotype" in tokens and "summary" in tokens:
        return "phenotype_summary"
    if "list" in tokens and "phenotype" in tokens:
        return "list_phenotypes"
    if "gene" in tokens and "profile" in tokens:
        return "gene_profile"
    if "search" in tokens and "gene" in tokens:
        return "search_gene"
    if "top" in tokens and "variant" in tokens:
        return "top_variants"

    return None


class ToolRouter:

    def __init__(self, llm: BaseChatModel):
        self.llm = llm

    def route(self, question: str) -> str:
        normalized = normalize_tool_name(question)
        if normalized:
            return normalized

        chain = ROUTER_PROMPT | self.llm

        response = chain.invoke(
            {
                "question": question
            }
        )

        return response.content.strip()