from fastapi import APIRouter, Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.routing import Mount

from app.config import Settings
from app.dependencies.auth import (
    validate_auth,
    with_admin_user,
    with_user_in_org,
)

__all__ = ["load_routers"]


def load_routers(app: FastAPI, settings: Settings) -> None:
    from app.account.service import router as user_router
    from app.agent.service import router as agent_router
    from app.billing.service import router as stripe_router
    from app.billing.webhook import router as billing_webhook_router
    from app.catalog.service import router as catalog_router
    from app.deployment.service import router as deployment_router
    from app.environment.service import router as env_router
    from app.execution.service import (
        org_exec_router,
        plan_exec_router,
        router as exec_router,
    )
    from app.experiment.service import router as exp_router
    from app.health.service import router as health_router
    from app.integration.service import router as integration_router
    from app.login.service import router as login_router
    from app.me.service import router as me_router
    from app.organization.service import router as org_router, top_level_router
    from app.plan.service import router as plan_router, shedulable_router
    from app.series.service import router as series_router
    from app.snapshot.service import router as snapshot_router
    from app.token.service import router as token_router

    webhook_router = APIRouter(prefix="/webhooks")

    api_router = APIRouter(
        prefix="/api/v1", dependencies=[Depends(validate_auth)]
    )

    admin_api_router = APIRouter(
        prefix="", dependencies=[Depends(with_admin_user)]
    )
    admin_api_router.include_router(user_router)

    needs_org_router = APIRouter(
        prefix="/organization/{org_id}",
        dependencies=[Depends(with_user_in_org)],
    )
    needs_org_router.include_router(org_exec_router)
    needs_org_router.include_router(org_router)
    needs_org_router.include_router(token_router)
    needs_org_router.include_router(deployment_router)
    needs_org_router.include_router(plan_exec_router)
    needs_org_router.include_router(plan_router)
    needs_org_router.include_router(exec_router)
    needs_org_router.include_router(stripe_router)
    needs_org_router.include_router(exp_router)
    needs_org_router.include_router(agent_router)
    needs_org_router.include_router(shedulable_router)
    needs_org_router.include_router(snapshot_router)
    needs_org_router.include_router(catalog_router)
    needs_org_router.include_router(series_router)
    needs_org_router.include_router(env_router)
    needs_org_router.include_router(integration_router)

    web_router = APIRouter(prefix="/api")

    needs_org_webrouter = APIRouter(
        prefix="/organization/{org_id}",
        dependencies=[Depends(with_user_in_org)],
    )
    needs_org_webrouter.include_router(org_exec_router, include_in_schema=False)
    needs_org_webrouter.include_router(org_router, include_in_schema=False)
    needs_org_webrouter.include_router(token_router, include_in_schema=False)
    needs_org_webrouter.include_router(
        deployment_router, include_in_schema=False
    )
    needs_org_webrouter.include_router(
        plan_exec_router, include_in_schema=False
    )
    needs_org_webrouter.include_router(plan_router, include_in_schema=False)
    needs_org_webrouter.include_router(exec_router, include_in_schema=False)
    needs_org_webrouter.include_router(stripe_router, include_in_schema=False)
    needs_org_webrouter.include_router(exp_router, include_in_schema=False)
    needs_org_webrouter.include_router(agent_router, include_in_schema=False)
    needs_org_webrouter.include_router(snapshot_router, include_in_schema=False)
    needs_org_webrouter.include_router(catalog_router, include_in_schema=False)
    needs_org_webrouter.include_router(series_router, include_in_schema=False)
    needs_org_webrouter.include_router(env_router, include_in_schema=False)
    needs_org_webrouter.include_router(
        integration_router, include_in_schema=False
    )

    webhook_router.include_router(billing_webhook_router)

    api_router.include_router(admin_api_router)
    api_router.include_router(needs_org_router)
    api_router.include_router(top_level_router)
    web_router.include_router(needs_org_webrouter)
    web_router.include_router(me_router)

    app.include_router(health_router)
    app.include_router(api_router)
    app.include_router(login_router)
    app.include_router(web_router)
    app.include_router(webhook_router)

    if settings.ENABLE_STATIC_SERVING:
        app.mount(
            settings.STATIC_MOUNT_POINT,
            StaticFiles(directory=settings.STATIC_DIRECTORY, html=True),
            name="public",
        )


def gen_routes(app: FastAPI | Mount):
    for route in app.routes:
        if isinstance(route, Mount):
            yield from (
                (f"{route.path}{path}", name) for path, name in gen_routes(route)
            )
        else:
            yield (
                route.path,
                "{}.{}".format(route.endpoint.__module__, route.endpoint.__qualname__),
            )


def list_routes(app: FastAPI) -> None:
    routes = sorted(set(gen_routes(app)))  # also readable enough
    for p, n in routes:
        print(f"{p} => {n}")
