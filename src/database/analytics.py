import duckdb

from config import DB_PATH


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

    def top_genes(self, limit=20):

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

    def shared_genes(self):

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

    def close(self):
        self.con.close()