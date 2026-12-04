import pytest
from pydantic import ValidationError

from backend.app.config import Settings


def test_production_settings_require_debug_disabled_and_strong_secret():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", DEBUG=True, SECRET_KEY="s" * 32)

    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", DEBUG=False, SECRET_KEY="short")

    settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        DEBUG=False,
        SECRET_KEY="s" * 32,
    )
    assert settings.DEBUG is False
