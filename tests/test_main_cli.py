from __future__ import annotations

import logging
from unittest.mock import Mock

import pytest

from webhook_bridge import __main__ as cli
from webhook_bridge.config import Settings


@pytest.mark.unit
def test_main_configures_logging_and_starts_uvicorn(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = Settings(host="127.0.0.1", port=9123, log_level="debug")
    from_env = Mock(return_value=settings)
    basic_config = Mock()
    run = Mock()
    monkeypatch.setattr(cli.Settings, "from_env", from_env)
    monkeypatch.setattr(cli.logging, "basicConfig", basic_config)
    monkeypatch.setattr(cli.uvicorn, "run", run)

    cli.main()

    from_env.assert_called_once_with()
    basic_config.assert_called_once_with(level="DEBUG")
    run.assert_called_once_with(
        "webhook_bridge.main:app",
        host="127.0.0.1",
        port=9123,
        log_level="debug",
        access_log=False,
    )
