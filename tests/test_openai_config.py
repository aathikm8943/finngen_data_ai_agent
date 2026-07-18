import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import os

from agent.graph import _build_llm


def test_build_llm_uses_configured_api_key(monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    llm = _build_llm()
    assert llm is not None
