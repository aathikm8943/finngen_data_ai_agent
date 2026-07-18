import re

import duckdb

from database.config import DB_PATH


def _normalize_phenotype_name(phenotype: str | None, con: duckdb.DuckDBPyConnection | None = None) -> str | None:
    if not phenotype:
        return None

    text = phenotype.strip().lower()
    if not text:
        return None

    normalized = re.sub(r"[^a-z0-9]+", " ", text).strip()

    aliases = {
        "hypertension": "finngen_R12_I9_HYPERTENSION",
        "type 2 diabetes": "finngen_R12_E4_TYPE_2_DIABETES",
        "coronary artery disease": "finngen_R12_I9_CORONARY_ARTERY_DISEASE",
        "coronary": "finngen_R12_I9_CORONARY_ARTERY_DISEASE",
        "asthma": "finngen_R12_ASTHMA",
        "depression": "finngen_R12_F5_DEPRESSION_DYSTHYMIA",
        "alzheimer": "finngen_R12_G6_ALZHEIMER",
        "alzheimer s disease": "finngen_R12_G6_ALZHEIMER",
        "breast cancer": "finngen_R12_C3_BREAST_EXALLC",
        "rheumatoid arthritis": "finngen_R12_M13_RHEUMATOID_ARTHRITIS",
    }

    if normalized in aliases:
        return aliases[normalized]

    if con is None:
        con = duckdb.connect(DB_PATH)

    available = [
        row[0] for row in con.execute(
            "SELECT DISTINCT phenotype FROM associations"
        ).fetchall()
    ]

    for candidate in available:
        candidate_text = candidate.lower()
        if normalized in candidate_text:
            return candidate

    return phenotype


class FinnGenAnalytics:

    def __init__(self):
        self.con = duckdb.connect(DB_PATH)

    # ----------------------------------------------------

    def list_phenotypes(self):

        return self.con.execute("""

            SELECT
                phenotype,
                COUNT(*) AS variants

            FROM associations

            GROUP BY phenotype

            ORDER BY phenotype

        """).fetchdf()

    # ----------------------------------------------------

    def top_variants(self, phenotype, limit=20):

        phenotype = _normalize_phenotype_name(phenotype, self.con)

        return self.con.execute("""

            SELECT

                nearest_gene,

                chromosome,

                position,

                rsid,

                beta,

                p_value

            FROM associations

            WHERE phenotype = ?

            ORDER BY p_value ASC

            LIMIT ?

        """, [phenotype, limit]).fetchdf()

    # ----------------------------------------------------

    def compare_phenotypes(self, phenotype1, phenotype2):

        phenotype1 = _normalize_phenotype_name(phenotype1, self.con)
        phenotype2 = _normalize_phenotype_name(phenotype2, self.con)

        return self.con.execute("""

        SELECT

            nearest_gene,

            phenotype,

            beta,

            p_value

        FROM associations

        WHERE phenotype IN (?,?)

        ORDER BY nearest_gene,p_value

        """, [phenotype1, phenotype2]).fetchdf()

    # ----------------------------------------------------

    def search_gene(self, gene):

        return self.con.execute("""

        SELECT *

        FROM associations

        WHERE lower(nearest_gene)=lower(?)

        ORDER BY p_value

        """, [gene]).fetchdf()

    # ----------------------------------------------------

    def strongest_effects(self, limit=20):

        return self.con.execute("""

        SELECT

            phenotype,

            nearest_gene,

            beta,

            p_value

        FROM associations

        ORDER BY abs(beta) DESC

        LIMIT ?

        """, [limit]).fetchdf()

    # ----------------------------------------------------

    def chromosome_summary(self):

        return self.con.execute("""

        SELECT

            chromosome,

            COUNT(*) variants

        FROM associations

        GROUP BY chromosome

        ORDER BY chromosome

        """).fetchdf()

    # ----------------------------------------------------

    def top_genes(self, phenotype=None, limit=20):

        phenotype = _normalize_phenotype_name(phenotype, self.con)

        if phenotype:
            return self.con.execute("""

            SELECT

                nearest_gene,

                COUNT(*) occurrences

            FROM associations

            WHERE phenotype = ?

            GROUP BY nearest_gene

            ORDER BY occurrences DESC

            LIMIT ?

            """, [phenotype, limit]).fetchdf()

        return self.con.execute("""

        SELECT

            nearest_gene,

            COUNT(*) occurrences

        FROM associations

        GROUP BY nearest_gene

        ORDER BY occurrences DESC

        LIMIT ?

        """, [limit]).fetchdf()

    # ----------------------------------------------------

    def shared_genes(self, phenotype1=None, phenotype2=None):

        phenotype1 = _normalize_phenotype_name(phenotype1, self.con)
        phenotype2 = _normalize_phenotype_name(phenotype2, self.con)

        if phenotype1 and phenotype2:
            return self.con.execute("""

            SELECT

                nearest_gene,

                COUNT(DISTINCT phenotype) diseases

            FROM associations

            WHERE phenotype IN (?, ?)

            GROUP BY nearest_gene

            HAVING diseases>1

            ORDER BY diseases DESC

            """, [phenotype1, phenotype2]).fetchdf()

        return self.con.execute("""

        SELECT

            nearest_gene,

            COUNT(DISTINCT phenotype) diseases

        FROM associations

        GROUP BY nearest_gene

        HAVING diseases>1

        ORDER BY diseases DESC

        """).fetchdf()

    # ----------------------------------------------------
        
    def dataset_statistics(self):

        return {
            "phenotypes": self.con.execute("""
                SELECT COUNT(DISTINCT phenotype)
                FROM associations
            """).fetchone()[0],

            "variants": self.con.execute("""
                SELECT COUNT(*)
                FROM associations
            """).fetchone()[0],

            "genes": self.con.execute("""
                SELECT COUNT(DISTINCT nearest_gene)
                FROM associations
                WHERE nearest_gene IS NOT NULL
                AND nearest_gene <> ''
            """).fetchone()[0],

            "chromosomes": self.con.execute("""
                SELECT COUNT(DISTINCT chromosome)
                FROM associations
            """).fetchone()[0],

            "smallest_pvalue": self.con.execute("""
                SELECT MIN(p_value)
                FROM associations
            """).fetchone()[0],

            "largest_effect": self.con.execute("""
                SELECT MAX(ABS(beta))
                FROM associations
            """).fetchone()[0],
        }

        # ----------------------------------------------------

    def phenotype_summary(self, phenotype):

        summary = self.con.execute("""

            SELECT

                COUNT(*) AS variant_count,

                COUNT(DISTINCT nearest_gene) AS gene_count,

                MIN(p_value) AS smallest_pvalue,

                MAX(ABS(beta)) AS largest_effect,

                AVG(beta) AS average_beta

            FROM associations

            WHERE phenotype = ?

        """, [phenotype]).fetchone()

        top_gene = self.con.execute("""

            SELECT

                nearest_gene,

                COUNT(*) occurrences

            FROM associations

            WHERE phenotype = ?

            GROUP BY nearest_gene

            ORDER BY occurrences DESC

            LIMIT 1

        """, [phenotype]).fetchone()

        chromosomes = self.con.execute("""

            SELECT DISTINCT chromosome

            FROM associations

            WHERE phenotype = ?

            ORDER BY chromosome

        """, [phenotype]).fetchall()

        return {
            "phenotype": phenotype,
            "variant_count": summary[0],
            "gene_count": summary[1],
            "smallest_pvalue": summary[2],
            "largest_effect": summary[3],
            "average_beta": summary[4],
            "top_gene": top_gene[0] if top_gene else None,
            "chromosomes": [c[0] for c in chromosomes],
        }

    # ----------------------------------------------------

    def gene_profile(self, gene):

        phenotypes = self.con.execute("""

            SELECT

                phenotype,

                beta,

                p_value,

                chromosome,

                rsid

            FROM associations

            WHERE lower(nearest_gene)=lower(?)

            ORDER BY p_value ASC

        """, [gene]).fetchdf()

        summary = self.con.execute("""

            SELECT

                COUNT(*) variants,

                COUNT(DISTINCT phenotype) diseases,

                MIN(p_value) best_pvalue,

                MAX(ABS(beta)) strongest_effect

            FROM associations

            WHERE lower(nearest_gene)=lower(?)

        """, [gene]).fetchone()

        return {
            "gene": gene,
            "summary": {
                "variants": summary[0],
                "phenotypes": summary[1],
                "best_pvalue": summary[2],
                "strongest_effect": summary[3],
            },
            "associations": phenotypes.to_dict(orient="records"),
        }

    def close(self):
        self.con.close()