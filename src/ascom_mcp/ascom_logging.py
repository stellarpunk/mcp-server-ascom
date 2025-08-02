"""Minimal structured logging for ASCOM MCP Server."""

import json
import logging
import os
import sys
from typing import Any
from pathlib import Path

# Configure logging to stderr (MCP requirement)
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(message)s")


class StructuredLogger:
    """Minimal structured logger for MCP servers with HIL test session support."""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.name = name
        self.test_session = os.environ.get("MCP_TEST_SESSION")
        self.test_handler = None
        
        # If in test session, also log to session file
        if self.test_session:
            session_path = Path(self.test_session)
            if session_path.exists():
                log_file = session_path / "events.jsonl"
                self.test_handler = logging.FileHandler(log_file)
                self.test_handler.setLevel(logging.DEBUG)
                self.test_handler.setFormatter(logging.Formatter("%(message)s"))
                self.logger.addHandler(self.test_handler)

    def _log(self, level: str, event: str, **kwargs: Any):
        """Log structured event."""
        entry = {
            "timestamp": logging.Formatter().formatTime(
                logging.LogRecord("", 0, "", 0, "", (), None)
            ),
            "level": level,
            "logger": self.name,
            "event": event,
            **kwargs,
        }
        getattr(self.logger, level)(json.dumps(entry))

    def info(self, event: str, **kwargs: Any):
        self._log("info", event, **kwargs)

    def error(self, event: str, **kwargs: Any):
        self._log("error", event, **kwargs)

    def debug(self, event: str, **kwargs: Any):
        self._log("debug", event, **kwargs)


# Usage example:
# logger = StructuredLogger("ascom.telescope")
# logger.info("telescope_connected", device_id="telescope_0", ra=5.5, dec=-5.4)
