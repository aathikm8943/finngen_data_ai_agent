import requests
from config import MANIFEST_FILE, MANIFEST_URL

def main():
    if MANIFEST_FILE.exists():
        print("Manifest already exists.")
        return

    print("Downloading manifest...")

    response = requests.get(MANIFEST_URL, timeout=60)
    response.raise_for_status()

    with open(MANIFEST_FILE, "wb") as f:
        f.write(response.content)

    print(f"Saved to {MANIFEST_FILE}")


if __name__ == "__main__":
    main()