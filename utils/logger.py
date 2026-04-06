# ============================================================
#  A'zamov AI Bot — Logging Setup
# ============================================================

import logging
import os
from logging.handlers import RotatingFileHandler
from config import LOG_LEVEL, LOG_FILE


def setup_logging():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    # Console (UTF-8 forced for Windows compatibility)
    import sys
    import io
    stream = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace") \
             if hasattr(sys.stdout, "buffer") else sys.stdout
    ch = logging.StreamHandler(stream)
    ch.setFormatter(fmt)
    root.addHandler(ch)

    # Rotating file
    fh = RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3)
    fh.setFormatter(fmt)
    root.addHandler(fh)

    # Silence noisy libs
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("aiogram").setLevel(logging.WARNING)
