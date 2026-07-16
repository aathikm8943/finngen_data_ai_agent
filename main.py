import pandas as pd

df = pd.read_csv("data/manifest/finngen_R12_manifest.tsv", sep="\t")

print(df.columns)
print(df.head())