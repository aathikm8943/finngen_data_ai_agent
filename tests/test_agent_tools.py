import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.tools import dataset_statistics


def test_dataset_statistics_tool_returns_mapping():
    payload = dataset_statistics.invoke({})
    assert isinstance(payload, dict)
    assert {'phenotypes', 'variants', 'genes', 'chromosomes', 'smallest_pvalue', 'largest_effect'} <= set(payload.keys())
