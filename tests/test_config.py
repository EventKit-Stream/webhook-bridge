from __future__ import annotations

import pytest

from webhook_bridge.config import Settings


@pytest.mark.unit
def test_settings_read_server_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOST", "127.0.0.1")
    monkeypatch.setenv("PORT", "9000")
    monkeypatch.setenv("LOG_LEVEL", "debug")

    assert Settings.from_env() == Settings(
        host="127.0.0.1",
        port=9000,
        log_level="debug",
    )


@pytest.mark.unit
@pytest.mark.parametrize("port", ["0", "65536"])
def test_settings_reject_out_of_range_port(monkeypatch: pytest.MonkeyPatch, port: str) -> None:
    monkeypatch.setenv("PORT", port)
    with pytest.raises(ValueError, match="PORT must be between"):
        Settings.from_env()


@pytest.mark.unit
def test_settings_reject_non_numeric_port(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PORT", "not-a-port")
    with pytest.raises(ValueError):
        Settings.from_env()
