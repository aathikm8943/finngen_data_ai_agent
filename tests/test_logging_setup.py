from pathlib import Path
import importlib
import sys


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def test_logging_directory_and_logger_created():
    module = importlib.import_module('agent.logging_config')
    logger = module.get_logger('test_logger')

    assert module.LOG_DIR.exists()
    assert logger.name == 'test_logger'
    assert logger.handlers
