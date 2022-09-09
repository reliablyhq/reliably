import os
import os.path
from tempfile import TemporaryDirectory

import pytest


def test_main_exports_an_app(envvars: bytes):
    try:
        here = os.getcwd()

        with TemporaryDirectory() as d:
            try:
                os.chdir(d)
                with open(os.path.join(d, ".env"), "wb") as f:
                    f.write(envvars)
                from app.main import app  # noqa
            finally:
                os.chdir(here)
    except ImportError:
        pytest.fail("the main module should export an app")
