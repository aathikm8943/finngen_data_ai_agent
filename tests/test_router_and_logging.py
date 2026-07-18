import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.graph import _extract_kwargs
from agent.logging_config import (
    DAG_LOG_FILE,
    STATE_LOG_FILE,
    get_dag_logger,
    get_state_logger,
)
from agent.router import normalize_tool_name
from agent.tools import top_genes


def test_normalize_tool_name_handles_common_variants():
    assert normalize_tool_name('top genes') == 'top_genes'
    assert normalize_tool_name('Compare phenotypes') == 'compare_phenotypes'
    assert normalize_tool_name('dataset statistics') == 'dataset_statistics'
    assert normalize_tool_name('totally unknown request') is None


def test_state_and_dag_loggers_create_separate_files():
    state_logger = get_state_logger()
    dag_logger = get_dag_logger()

    assert state_logger.name == 'finngen_agent.state'
    assert dag_logger.name == 'finngen_agent.dag'
    assert STATE_LOG_FILE.exists()
    assert DAG_LOG_FILE.exists()


def test_top_genes_tool_accepts_default_argument_schema():
    payload = top_genes.invoke({'phenotype': 'diabetes', 'limit': 5})
    assert isinstance(payload, list)


def test_extract_kwargs_for_gene_queries():
    kwargs = _extract_kwargs('search_gene', 'Find the strongest gene associations for APOE', {})
    assert kwargs == {'gene': 'APOE'}
