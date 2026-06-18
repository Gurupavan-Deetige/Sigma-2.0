"""Startup tests for Sigma 2.0 Phase 1."""

from __future__ import annotations

from pathlib import Path

from main import STARTUP_MESSAGES, main


def test_startup_outputs_phase_one_messages(capsys) -> None:
    """Sigma should print the expected Phase 1 startup sequence."""

    exit_code = main()
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out.splitlines() == list(STARTUP_MESSAGES)


def test_startup_logs_to_logs_directory(capsys) -> None:
    """Startup should print messages and create the Phase 1 log file."""

    main()
    captured = capsys.readouterr()
    project_root = Path(__file__).resolve().parents[1]

    assert captured.out.splitlines() == list(STARTUP_MESSAGES)
    assert (project_root / "logs" / "sigma.log").exists()
