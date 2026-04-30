import importlib

import pytest


def test_demo_key_disabled_by_default(monkeypatch):
    monkeypatch.delenv("API_KEYS", raising=False)
    monkeypatch.delenv("ALLOW_DEMO_KEY", raising=False)
    monkeypatch.delenv("ENV", raising=False)

    import src.services.api_gateway.main as gateway

    importlib.reload(gateway)

    assert gateway.API_KEYS == {}


def test_production_requires_restricted_cors(monkeypatch):
    monkeypatch.setenv("ENV", "production")
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)

    import src.services.api_gateway.main as gateway

    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS"):
        importlib.reload(gateway)


def test_demo_key_can_be_explicitly_enabled_for_dev(monkeypatch):
    monkeypatch.delenv("API_KEYS", raising=False)
    monkeypatch.setenv("ALLOW_DEMO_KEY", "1")
    monkeypatch.setenv("ALLOWED_ORIGINS", "*")
    monkeypatch.delenv("ENV", raising=False)

    import src.services.api_gateway.main as gateway

    importlib.reload(gateway)

    assert gateway.API_KEYS == {"demo-key": "free"}
