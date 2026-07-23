"""Logging configuration for the MCP server process."""

from __future__ import annotations

import logging
import os


def configure_logging() -> None:
    """Configure concise stderr logging without interfering with MCP stdio."""
    level_name = os.getenv("FINRESEARCH_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
