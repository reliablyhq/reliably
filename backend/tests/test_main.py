import pytest


def test_main_exports_an_app():
    try:
        from app.main import app  # noqa
    except ImportError:
        pytest.fail("the main module should export an app")
