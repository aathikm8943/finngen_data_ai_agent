import logging
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "agent.log"
STATE_LOG_FILE = LOG_DIR / "agent_state.log"
DAG_LOG_FILE = LOG_DIR / "agent_dag.log"


def _build_logger(name: str, log_file: Path) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logger.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    logger.propagate = False
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    logger_name = name or "finngen_agent"
    return _build_logger(logger_name, LOG_FILE)


def get_state_logger() -> logging.Logger:
    return _build_logger("finngen_agent.state", STATE_LOG_FILE)


def get_dag_logger() -> logging.Logger:
    return _build_logger("finngen_agent.dag", DAG_LOG_FILE)
