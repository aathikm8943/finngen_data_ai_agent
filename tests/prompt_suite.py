import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.graph import FinnGenAgent

PROMPTS = [
    'Summarize the overall dataset',
    'List the top 10 genes and explain their relevance',
    'Compare type 2 diabetes and coronary artery disease',
    'Find the strongest gene associations for APOE',
    'Show me the top variants for hypertension',
    'What are the strongest effects in the dataset',
    'Summarize chromosome-level patterns',
    'Which genes are shared between multiple phenotypes',
]


def run_suite():
    agent = FinnGenAgent()
    for index, prompt in enumerate(PROMPTS, start=1):
        print(f'--- Prompt {index}: {prompt}')
        print(agent.chat(prompt))
        print()


if __name__ == '__main__':
    run_suite()
