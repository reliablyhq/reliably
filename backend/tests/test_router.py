from fastapi import FastAPI
from fastapi.routing import APIRoute


def test_load_all_routers(application: FastAPI) -> None:
    EXPECTED_ROUTES = [
        APIRoute("/user/", lambda: None),
        APIRoute("/user/{user_id}", lambda: None),
        APIRoute("/organization/", lambda: None),
        APIRoute("/organization/{org_id}", lambda: None),
        APIRoute("/organization/{org_id}/users", lambda: None),
    ]

    for r in application.router.routes:
        if isinstance(r, APIRoute):
            for er in EXPECTED_ROUTES[:]:
                if r.path == er.path:
                    EXPECTED_ROUTES.remove(er)
                    break

    assert EXPECTED_ROUTES == []
