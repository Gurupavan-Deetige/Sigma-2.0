"""Sigma 2.0 Phase 1 startup entry point.

Phase 1 initializes the Sigma Kernel and proves basic event delivery. No AI,
memory, reasoning, voice, or vision logic belongs here yet.
"""

from __future__ import annotations

from pathlib import Path

from kernel.config import load_config
from kernel.demo_modules import LoggerModule, MonitorModule
from kernel.kernel import SigmaKernel
from kernel.logger import configure_logger

PROJECT_ROOT = Path(__file__).resolve().parent
CONFIG_PATH = PROJECT_ROOT / "config.json"
LOG_DIR = PROJECT_ROOT / "logs"

STARTUP_MESSAGES: tuple[str, ...] = (
    "Sigma 2.0 Starting...",
    "Kernel Initialized",
    "Modules Registered",
    "Publishing SYSTEM_START",
    "LoggerModule Received SYSTEM_START",
    "MonitorModule Received SYSTEM_START",
    "System Ready",
)


def main() -> int:
    """Load configuration, initialize the kernel, and publish startup events."""

    logger = configure_logger(LOG_DIR)

    try:
        config = load_config(CONFIG_PATH)
        logger = configure_logger(LOG_DIR, debug=config.debug)
        logger.info("Loaded configuration for %s v%s", config.project_name, config.version)

        def emit(message: str) -> None:
            print(message)
            logger.info(message)

        emit("Sigma 2.0 Starting...")

        kernel = SigmaKernel()
        emit("Kernel Initialized")

        kernel.register_module("LoggerModule", LoggerModule(output=emit))
        kernel.register_module("MonitorModule", MonitorModule(output=emit))
        emit("Modules Registered")

        emit("Publishing SYSTEM_START")
        kernel.start()

        emit("System Ready")

        return 0
    except Exception:
        logger.exception("Sigma 2.0 startup failed")
        raise


if __name__ == "__main__":
    raise SystemExit(main())
