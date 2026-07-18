import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.graph import FinnGenAgent


def main() -> None:
    prompt = " ".join(sys.argv[1:]).strip()
    if not prompt:
        prompt = "Summarize the overall dataset"

    agent = FinnGenAgent()
    print(agent.chat(prompt))


if __name__ == "__main__":
    main()