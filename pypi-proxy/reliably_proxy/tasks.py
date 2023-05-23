import httpx

METADATA_BASE = "http://metadata.google.internal/computeMetadata/v1"
METADATA_TOKEN_URL = f"{METADATA_BASE}/instance/service-accounts/default/token"


async def get_gcp_token() -> str | None:
    token = None

    async with httpx.AsyncClient(http2=True) as client:
        r = await client.get(
            METADATA_TOKEN_URL,
            headers={
                "Metadata-Flavor": "Google",
            },
        )
        if r.status_code > 399:
            return None

        token = r.json()["access_token"]

    return token
