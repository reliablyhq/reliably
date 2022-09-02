from cryptography.fernet import Fernet

from app.config import Settings
from app.crypto import decrypt, encrypt


def test_encrypt_noop(settings: Settings) -> None:
    encrypt("hello", settings) == b"hello"


def test_decrypt_noop(settings: Settings) -> None:
    decrypt(b"hello", settings) == "hello"


def test_encrypt_with_cryptography(settings: Settings) -> None:
    settings.CRYPTO_PROVIDER = "cryptography"
    settings.CRYPTO_CRYPTOGRAPHY_SECRET_KEY = Fernet.generate_key()
    decrypt(encrypt("hello", settings), settings) == "hello"
