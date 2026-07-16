from analytics import FinnGenAnalytics

db = FinnGenAnalytics()

print("\nPhenotypes")
print(db.list_phenotypes())

print("\nTop Genes")
print(db.top_genes())

print("\nChromosome Summary")
print(db.chromosome_summary())

print("\nStrongest Effects")
print(db.strongest_effects())

db.close()