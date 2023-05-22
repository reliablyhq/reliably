import pytest
from cryptography.fernet import Fernet

from reliably_app.config import Settings
from reliably_app.crypto import decrypt, encrypt


def test_encrypt_noop(settings: Settings) -> None:
    settings.CRYPTO_PROVIDER = "none"
    encrypt("hello", settings) == b"hello"


def test_decrypt_noop(settings: Settings) -> None:
    settings.CRYPTO_PROVIDER = "none"
    decrypt(b"hello", settings) == "hello"


def test_encrypt_with_cryptography(settings: Settings) -> None:
    settings.CRYPTO_PROVIDER = "cryptography"
    settings.CRYPTO_CRYPTOGRAPHY_SECRET_KEY = Fernet.generate_key()
    decrypt(encrypt("hello", settings), settings) == "hello"


def test_encrypt_with_cryptography_requires_a_key(settings: Settings) -> None:
    settings.CRYPTO_PROVIDER = "cryptography"

    with pytest.raises(ValueError):
        encrypt("hello", settings)


def test_decrypt_with_cryptography_requires_a_key(settings: Settings) -> None:
    settings.CRYPTO_PROVIDER = "cryptography"

    with pytest.raises(ValueError):
        decrypt(b"hello", settings)


def test_encrypt_with_cryptography_requires_secret_key(settings: Settings):
    settings.CRYPTO_PROVIDER = "cryptography"
    settings.CRYPTO_CRYPTOGRAPHY_SECRET_KEY = None

    with pytest.raises(ValueError):
        encrypt("hello", settings)


def test_decrypt_with_cryptography_requires_secret_key(settings: Settings):
    settings.CRYPTO_PROVIDER = "cryptography"
    settings.CRYPTO_CRYPTOGRAPHY_SECRET_KEY = None

    with pytest.raises(ValueError):
        decrypt(b"hello", settings)
