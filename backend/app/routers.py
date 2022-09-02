from fastapi import FastAPI

__all__ = ["load_routers"]


def load_routers(app: FastAPI) -> None:
    from app.account.service import router as user_router
    from app.organization.service import router as org_router

    app.include_router(user_router)
    app.include_router(org_router)
