"""Exercise Redis startup in a fresh namespace without contacting Redis."""

from pathlib import Path
from runpy import run_path
from unittest.mock import Mock

import pytest
import redis


@pytest.mark.parametrize("scenario", ["connected", "failed", "unconfigured"])
def test_redis_startup_keeps_credentials_private(
    scenario, monkeypatch, capsys, caplog
):
    backend = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(backend))
    password = "dummy-redis-password"
    url = f"redis://default:{password}@redis.invalid:6379/0"
    connect = Mock()
    monkeypatch.setattr(redis, "from_url", connect)
    if scenario == "unconfigured":
        monkeypatch.delenv("REDIS_URL", raising=False)
    else:
        monkeypatch.setenv("REDIS_URL", url)
    if scenario == "failed":
        connect.return_value.ping.side_effect = redis.ConnectionError(
            f"Connection refused for {url}"
        )

    client = run_path(str(backend / "app" / "main.py"))["redis_client"]
    captured = capsys.readouterr()
    output = captured.out + captured.err + caplog.text
    assert url not in output
    assert password not in output

    if scenario == "unconfigured":
        connect.assert_not_called()
        assert client is None
        assert "REDIS_URL not set" in output
        return

    connect.assert_called_once_with(url, decode_responses=True)
    connect.return_value.ping.assert_called_once_with()
    if scenario == "failed":
        assert client is None
        assert "Could not connect to Redis" in output
    else:
        assert client is connect.return_value
        assert "Redis connection successful" in output
