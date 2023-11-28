import importlib.resources
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI
from fastapi.staticfiles import StaticFiles

try:
    import Secweb

    HAS_SECWEB = True
except ImportError:
    HAS_SECWEB = False

from reliably_app.config import Settings
from reliably_app.dependencies.auth import (
    validate_auth,
    with_admin_user,
    with_user_in_org,
)

__all__ = ["load_routers"]
logger = logging.getLogger("reliably_app")


def load_routers(app: FastAPI, settings: Settings) -> None:
    from reliably_app.account.service import router as user_router
    from reliably_app.agent.service import router as agent_router
    from reliably_app.assistant.service import router as assistant_router
    from reliably_app.billing.service import router as stripe_router
    from reliably_app.billing.webhook import router as billing_webhook_router
    from reliably_app.catalog.service import router as catalog_router
    from reliably_app.deployment.service import router as deployment_router
    from reliably_app.environment.service import router as env_router
    from reliably_app.execution.service import (
        org_exec_router,
        plan_exec_router,
        router as exec_router,
    )
    from reliably_app.experiment.service import router as exp_router
    from reliably_app.health.service import router as health_router
    from reliably_app.integration.service import router as integration_router
    from reliably_app.login.service import router as login_router
    from reliably_app.me.service import router as me_router
    from reliably_app.organization.service import (
        router as org_router,
        top_level_router,
    )
    from reliably_app.plan.service import (
        router as plan_router,
        shedulable_router,
    )
    from reliably_app.series.service import router as series_router
    from reliably_app.snapshot.service import router as snapshot_router
    from reliably_app.token.service import router as token_router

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
    needs_org_router.include_router(assistant_router)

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
    needs_org_webrouter.include_router(
        assistant_router, include_in_schema=False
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
        static_dir = settings.STATIC_DIRECTORY
        if static_dir is None:
            with importlib.resources.path("reliably_app", "www") as p:
                static_dir = p.absolute()

        p = Path(static_dir)
        if not p.is_dir():
            raise ValueError(
                f"Cannot serve frontend from {static_dir}, it's not a directory"
            )

        logger.debug(f"Serving frontend from directory {static_dir}")

        app.mount(
            f"{settings.STATIC_MOUNT_POINT}templates",
            StaticFiles(directory=static_dir / "templates", html=False),
            name="templates",
        )

        app.mount(
            settings.STATIC_MOUNT_POINT,
            StaticFiles(directory=static_dir, html=True),
            name="public",
        )

        if HAS_SECWEB:
            app.add_middleware(
                Secweb.CacheControl.CacheControlMiddleware.CacheControl,
                Option={
                    "s-maxage": 600,
                    "must-revalidate": True,
                    "no-transform": True,
                },
            )
            app.add_middleware(Secweb.XContentTypeOptions.XContentTypeOptions)
            app.add_middleware(
                Secweb.XFrameOptions.XFrame,
                Option={"X-Frame-Options": "SAMEORIGIN"},
            )
            app.add_middleware(
                Secweb.xXSSProtection.xXSSProtection,
                Option={"X-XSS-Protection": "0"},
            )
            app.add_middleware(
                Secweb.ReferrerPolicy.ReferrerPolicy,
                Option={"Referrer-Policy": "no-referrer-when-downgrade"},
            )
            app.add_middleware(
                Secweb.ContentSecurityPolicy.ContentSecurityPolicyMiddleware.ContentSecurityPolicy,  # noqa
                Option={
                    "default-src": ["'self'"],
                    "script-src": [
                        "'self'",
                        "'unsafe-inline'",
                        "'wasm-unsafe-eval'",
                        "data:",
                    ],
                    "img-src": [
                        "'self'",
                        "https://avatars.githubusercontent.com",
                        "https://lh3.googleusercontent.com",
                        "data:",
                    ],
                    "style-src": ["'self'", "'unsafe-inline'"],
                    "connect-src": ["'self'"],
                },
                script_nonce=False,
                style_nonce=False,
            )
