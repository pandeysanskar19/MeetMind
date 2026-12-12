
from meetmind.core.config import settings


def test_default_application_settings():
    assert settings.APP_NAME == "MeetMind API"
    assert settings.APP_VERSION == "0.1.0"


def test_default_environment():
    assert settings.ENVIRONMENT == "development"


def test_default_debug_mode():
    assert settings.DEBUG is True
