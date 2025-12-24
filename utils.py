import os
from rich.console import Console
from rich.logging import RichHandler
import logging

console = Console()

# Data directory for persistent storage (failure logs, improvement history)
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def ensure_data_dir() -> str:
    """
    Ensures the data directory exists for storing logs and history.
    
    Returns:
        The absolute path to the data directory.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    return DATA_DIR


def setup_logging():
    logging.basicConfig(
        level="INFO",
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True)]
    )
    return logging.getLogger("rich")


logger = setup_logging()
