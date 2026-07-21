"""Centralized structured logging helpers."""

import logging


def configure_logging(level: str) -> None:
    """Configure a concise structured-compatible process logger."""

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def get_logger(name: str) -> logging.Logger:
    """Return a named application logger."""

    return logging.getLogger(name)
