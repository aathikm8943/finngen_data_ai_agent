import pandas as pd
import requests

from pathlib import Path
from tqdm import tqdm

from config import (
    MANIFEST_FILE,
    RAW_DIR,
    METADATA_DIR,
    TARGET_PHENOTYPES,
)


def download(url: str, output_path: Path):

    if output_path.exists():
        print(f"Skipping {output_path.name}")
        return

    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()

    total = int(response.headers.get("content-length", 0))

    with open(output_path, "wb") as f:
        with tqdm(
            total=total,
            unit="B",
            unit_scale=True,
            desc=output_path.name,
        ) as pbar:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))


def main():

    df = pd.read_csv(MANIFEST_FILE, sep="\t")

    print("Columns:\n")
    print(df.columns.tolist())

    print("\nTotal phenotypes:", len(df))

    phenotype_column = df.columns[0]

    matched = []

    for keyword in TARGET_PHENOTYPES:

        temp = df[
            df[phenotype_column]
            .str.lower()
            .str.contains(keyword, na=False)
        ]

        matched.append(temp)

    selected = pd.concat(matched).drop_duplicates()

    print("\nMatched:")
    print(selected)

    metadata = []

    for _, row in selected.iterrows():

        url = row.iloc[-1]

        filename = url.split("/")[-1]

        output = RAW_DIR / filename

        print(f"\nDownloading {filename}")

        download(url, output)

        metadata.append(
            {
                "phenotype": row.iloc[0],
                "file": filename,
                "url": url,
            }
        )

    pd.DataFrame(metadata).to_csv(
        METADATA_DIR / "downloaded_files.csv",
        index=False,
    )

    print("\nDone.")


if __name__ == "__main__":
    main()