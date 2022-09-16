from fastapi import FastAPI
from fastapi.routing import APIRoute

ROUTES = """
/api/v1/user/{user_id}
/api/v1/user
/api/v1/organization
/api/v1/organization/{org_id}/
/api/v1/organization/{org_id}/users
/api/v1/organization/{org_id}/users
/api/v1/organization/{org_id}/users/{user_id}
/api/v1/organization/{org_id}/tokens
/api/v1/organization/{org_id}/tokens
/api/v1/organization/{org_id}/tokens/{token_id}
/api/v1/organization/{org_id}/tokens/{token_id}
/api/v1/organization/{org_id}/deployments
/api/v1/organization/{org_id}/deployments
/api/v1/organization/{org_id}/deployments/{dep_id}
/api/v1/organization/{org_id}/deployments/{dep_id}
/api/v1/organization/{org_id}/plans
/api/v1/organization/{org_id}/plans
/api/v1/organization/{org_id}/plans/{plan_id}
/api/v1/organization/{org_id}/plans/{plan_id}
/api/v1/organization/{org_id}/plans/{plan_id}/status
/api/v1/organization/{org_id}/plans/{plan_id}/executions
/api/v1/organization/{org_id}/experiments
/api/v1/organization/{org_id}/experiments
/api/v1/organization/{org_id}/experiments/{exp_id}
/api/v1/organization/{org_id}/experiments/{exp_id}
/api/v1/organization/{org_id}/experiments/{exp_id}/executions
/api/v1/organization/{org_id}/experiments/{exp_id}/executions
/api/v1/organization/{org_id}/executions

/login/with/{provider}
/login/with/github/authorized
/me/info
/me/tokens
/organization/{org_id}/
/organization/{org_id}/users
/organization/{org_id}/users
/organization/{org_id}/users/{user_id}
/organization/{org_id}/tokens
/organization/{org_id}/tokens
/organization/{org_id}/tokens/{token_id}
/organization/{org_id}/tokens/{token_id}
/organization/{org_id}/deployments
/organization/{org_id}/deployments
/organization/{org_id}/deployments/{dep_id}
/organization/{org_id}/deployments/{dep_id}
/organization/{org_id}/plans
/organization/{org_id}/plans
/organization/{org_id}/plans/{plan_id}
/organization/{org_id}/plans/{plan_id}
/organization/{org_id}/plans/{plan_id}/status
/organization/{org_id}/plans/{plan_id}/executions
/organization/{org_id}/experiments
/organization/{org_id}/experiments
/organization/{org_id}/experiments/{exp_id}
/organization/{org_id}/experiments/{exp_id}
/organization/{org_id}/experiments/{exp_id}/executions
/organization/{org_id}/experiments/{exp_id}/executions
/organization/{org_id}/executions
"""


def test_load_all_routers(application: FastAPI) -> None:
    EXPECTED_ROUTES = []

    for r in ROUTES.split("\n"):
        r = r.strip()
        if not r:
            continue
        EXPECTED_ROUTES.append(APIRoute(r, lambda: None))

    for r in application.router.routes:
        if isinstance(r, APIRoute):
            print(r.path)
            for er in EXPECTED_ROUTES[:]:
                if r.path == er.path:
                    EXPECTED_ROUTES.remove(er)
                    break

    assert len(EXPECTED_ROUTES) == 0, print(
        list(r.path for r in EXPECTED_ROUTES)
    )
