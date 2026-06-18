"""Configuration loading for Sigma 2.0 Phase 0."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AppConfig:
    """Application configuration values required during Phase 0 startup."""

    project_name: str
    version: str
    debug: bool


def load_config(config_path: str | Path) -> AppConfig:
    """Load and validate the Sigma configuration file."""

    path = Path(config_path)

    with path.open("r", encoding="utf-8") as config_file:
        raw_config: Any = json.load(config_file)

    if not isinstance(raw_config, dict):
        raise ValueError("Configuration file must contain a JSON object.")

    required_keys = ("project_name", "version", "debug")
    missing_keys = [key for key in required_keys if key not in raw_config]
    if missing_keys:
        missing = ", ".join(missing_keys)
        raise ValueError(f"Configuration file is missing required keys: {missing}")

    return AppConfig(
        project_name=str(raw_config["project_name"]),
        version=str(raw_config["version"]),
        debug=bool(raw_config["debug"]),
    )
