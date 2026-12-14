import logging
import sys

from docmind.config import Settings

LOG_FORMAT = "%(asctime)s %(levelname)-8s %(name)s: %(message)s"

def setup_logging(settings: Settings) -> None:
    """Send all log records to stderr at the configured level."""
    logging.basicConfig(
        stream=sys.stderr,
        level=settings.log_level,
        format=LOG_FORMAT,
        force=True,
    )    
