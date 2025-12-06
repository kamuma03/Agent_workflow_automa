from rich.console import Console
from rich.logging import RichHandler
import logging

console = Console()

def setup_logging():
    logging.basicConfig(
        level="INFO",
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True)]
    )
    return logging.getLogger("rich")

logger = setup_logging()
