"""Central logging configuration for GR-DAS services."""

from __future__ import annotations

import logging
import os
from functools import lru_cache

LEVEL_MAP = {
    'CRITICAL': logging.CRITICAL,
    'ERROR': logging.ERROR,
    'WARNING': logging.WARNING,
    'INFO': logging.INFO,
    'DEBUG': logging.DEBUG,
    'NOTSET': logging.NOTSET,
}


@lru_cache(maxsize=1)
def configure(level: str | None = None) -> logging.Logger:
    """Configure the root GR-DAS logger once and return it."""
    log_level = LEVEL_MAP.get((level or os.getenv('GR_DAS_LOG_LEVEL', 'INFO')).upper(), logging.INFO)
    logger = logging.getLogger('gr_das')
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                fmt='[%(asctime)s] %(levelname)s %(name)s: %(message)s',
                datefmt='%H:%M:%S',
            )
        )
        logger.addHandler(handler)
    logger.setLevel(log_level)
    logger.propagate = False
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a child logger under the GR-DAS namespace."""
    root = configure()
    return root.getChild(name) if name else root
