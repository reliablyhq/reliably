from fastapi import FastAPI
from fastapi.routing import APIRoute


def test_load_all_routers(app: FastAPI) -> None:
    EXPECTED_ROUTES = [
        "/user/",
    ]

    for r in app.router.routes:
        if isinstance(r, APIRoute):
            assert r.path in EXPECTED_ROUTES
            EXPECTED_ROUTES.remove(r.path)

    assert EXPECTED_ROUTES == []
