from cryptography.fernet import Fernet

from app.config import Settings

__all__ = ["encrypt", "decrypt"]


def encrypt(text: str, settings: Settings) -> bytes:
    data = text.encode("utf-8")

    if settings.CRYPTO_PROVIDER == "gcloud-kms":  # pragma: no cover
        return _encrypt_with_gcloud_kms(
            data, settings.CRYPTO_GCLOUD_KMS_KEY_NAME)
    elif settings.CRYPTO_PROVIDER == "cryptography":
        return _encrypt_with_cryptography(
            data, settings.CRYPTO_CRYPTOGRAPHY_SECRET_KEY)
    elif settings.CRYPTO_PROVIDER == "none":
        return data


def decrypt(data: bytes, settings: Settings) -> str:
    if settings.CRYPTO_PROVIDER == "gcloud-kms":  # pragma: no cover
        text = _decrypt_with_gcloud_kms(
            data, settings.CRYPTO_GCLOUD_KMS_KEY_NAME)
    elif settings.CRYPTO_PROVIDER == "cryptography":
        text = _decrypt_with_cryptography(
            data, settings.CRYPTO_CRYPTOGRAPHY_SECRET_KEY)
    elif settings.CRYPTO_PROVIDER == "none":
        text = data

    return text.decode('utf-8')


def _encrypt_with_gcloud_kms(data: bytes, keyname: str) -> bytes:  # pragma: no cover
    from google.cloud import kms
    import google_crc32c

    client = kms.KeyManagementServiceClient()
    response = client.encrypt(request={'name': keyname, 'plaintext': data})

    if not response.verified_plaintext_crc32c:
        raise Exception("Corruption of the request during transit")
    
    if not response.ciphertext_crc32c == google_crc32c.value(
            response.ciphertext
        ):
        raise Exception("Corruption of the response during transit")

    return response.ciphertext


def _encrypt_with_cryptography(data: bytes, secret_key: str) -> bytes:
    """
    Mostly used in development mode when no access to a KMS.
    Don't use it beyond that.
    """
    f = Fernet(secret_key)
    return f.encrypt(data)


def _decrypt_with_gcloud_kms(data: bytes, keyname: str) -> bytes:  # pragma: no cover
    from google.cloud import kms
    client = kms.KeyManagementServiceClient()
    return client.decrypt(request={'name': keyname, 'plaintext': data})


def _decrypt_with_cryptography(data: bytes, secret_key: str) -> bytes:
    f = Fernet(secret_key)
    return f.decrypt(data)
