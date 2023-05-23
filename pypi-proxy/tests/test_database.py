import os
import ssl
import tempfile
from pathlib import Path
from typing import Tuple

import pytest
import trustme

from reliably_proxy.config import Settings
from reliably_proxy.database import (
    create_connect_args,
    create_ssl_context,
    get_or_make_file,
)


@pytest.fixture
def with_fake_files() -> Tuple[str, str, str]:
    with tempfile.TemporaryDirectory() as d:
        c = Path(os.path.join(d, "client.crt"))
        c.touch()
        k = Path(os.path.join(d, "client.key"))
        k.touch()
        s = Path(os.path.join(d, "server.crt"))
        s.touch()
        yield c, k, s


def test_connect_args_without_ssl(settings: Settings):
    args = create_connect_args(settings)

    assert "sslcert" not in args
    assert "sslkey" not in args
    assert "sslrootcert" not in args
    assert "sslmode" not in args
    assert "hostaddr" not in args


def test_connect_args_without_ssl_but_with_hostaddr(settings: Settings):
    settings.DATABASE_HOSTADDR = "localhost:5432"
    args = create_connect_args(settings)

    assert "sslcert" not in args
    assert "sslkey" not in args
    assert "sslrootcert" not in args
    assert "sslmode" not in args
    assert args["hostaddr"] == settings.DATABASE_HOSTADDR


def test_connect_args_with_ssl_allow(settings: Settings):
    settings.DATABASE_WITH_SSL = True
    args = create_connect_args(settings)

    assert args["sslcert"] is None
    assert args["sslkey"] is None
    assert args["sslrootcert"] is None
    assert args["sslmode"] == "allow"

    assert "hostaddr" not in args


def test_connect_args_with_ssl_require(settings: Settings, with_fake_files):
    c, k, s = with_fake_files
    settings.DATABASE_WITH_SSL = True
    settings.DATABASE_SSL_CLIENT_CERT_FILE = c
    settings.DATABASE_SSL_CLIENT_KEY_FILE = k
    args = create_connect_args(settings)

    assert args["sslcert"] == c
    assert args["sslkey"] == k
    assert args["sslrootcert"] is None
    assert args["sslmode"] == "require"

    assert "hostaddr" not in args


def test_connect_args_with_ssl_full(settings: Settings, with_fake_files):
    c, k, s = with_fake_files
    settings.DATABASE_WITH_SSL = True
    settings.DATABASE_SSL_CLIENT_CERT_FILE = c
    settings.DATABASE_SSL_CLIENT_KEY_FILE = k
    settings.DATABASE_SSL_SERVER_CA_FILE = s

    args = create_connect_args(settings)

    assert args["sslcert"] == c
    assert args["sslkey"] == k
    assert args["sslrootcert"] == s
    assert args["sslmode"] == "verify-ca"

    assert "hostaddr" not in args


def test_create_ssl_context_without_ssl(settings: Settings):
    ctx = create_ssl_context(settings)
    assert ctx is None


def test_create_ssl_context_with_ssl(settings: Settings):
    settings.DATABASE_WITH_SSL = True

    ca = trustme.CA()
    server_cert = ca.issue_cert("example.com")

    with server_cert.cert_chain_pems[0].tempfile() as server_path:
        with ca.cert_pem.tempfile() as ca_path:
            with ca.private_key_pem.tempfile() as key_path:
                settings.DATABASE_SSL_CLIENT_CERT_FILE = ca_path
                settings.DATABASE_SSL_CLIENT_KEY_FILE = key_path
                settings.DATABASE_SSL_SERVER_CA_FILE = server_path

                ctx = create_ssl_context(settings)

                assert ctx is not None
                assert ctx.check_hostname is False
                assert ctx.verify_mode == ssl.CERT_REQUIRED


def test_get_or_make_file_with_no_candidate():
    assert get_or_make_file(None) is None


def test_get_or_make_file_with_a_filename():
    assert get_or_make_file(__file__) == __file__


def test_get_or_make_file_with_some_content_returns_a_filepath():
    f = get_or_make_file("hello")
    assert os.path.isfile(f)
    assert open(f).read() == "hello"
