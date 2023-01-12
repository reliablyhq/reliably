from base64 import b64encode
from typing import Callable, Dict, Tuple

import orjson
from authlib.integrations.starlette_client import StarletteOAuth2App
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app import account, agent, execution, experiment, organization, series
from app.database import SessionLocal
from app.dependencies.database import get_db

from . import oauth
from .providers.github import GitHub, map_userinfo as map_github_user_info

router = APIRouter(prefix="/login")
OAUTH_PROVIDERS = {"github": GitHub}


@router.get(
    "/with/{provider}",
    response_model=None,
    status_code=status.HTTP_302_FOUND,
    description="Redirect to the appropriate OpenID provider to allow/deny",
    tags=["Auth"],
    summary="Redirect to the OpenID provider",
    responses={
        status.HTTP_302_FOUND: {
            "model": None,
            "description": "Redirects to OpenID provider authentication page",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Unsupported OpenID provider",
        },
    },
)
async def login_with_provider(request: Request, provider: str) -> None:
    if provider not in OAUTH_PROVIDERS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    client = oauth.create_client(provider)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    state: Dict[str, str] = {}
    redirect_uri = request.url_for(f"auth_with_{provider}")
    response = await client.authorize_redirect(
        request,
        redirect_uri=redirect_uri,
        state=b64encode(orjson.dumps(state)).decode("utf-8"),
    )

    # some reverse proxies fail when content length is missing
    # they believe the connection was interrupted. It's a debatable point in
    # HTTP standards
    response.headers["content-length"] = "0"

    return response


@router.get(
    "/with/github/authorized",
    response_class=RedirectResponse,
    status_code=status.HTTP_302_FOUND,
    description="Redirected to the authenticated page from GitHub",
    tags=["Auth"],
    summary="Redirect to an authenticated page",
)
async def auth_with_github(
    request: Request,
    code: str,
    state: str | None = None,
    id_token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> str:
    org, user = await auth_with(
        request, oauth.github, map_github_user_info, code, state, id_token, db
    )
    request.session["user"] = str(user.id)  # type: ignore
    return f"/authorized?context={org.id}"


async def auth_with(
    request: Request,
    remote: StarletteOAuth2App,
    user_info_mapper: Callable,
    code: str,
    state: str | None = None,
    id_token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> Tuple[organization.models.Organization, account.models.User | None]:
    if code:
        token = await remote.authorize_access_token(request)
        if id_token:
            token["id_token"] = id_token
    elif id_token:
        token = {"id_token": id_token}
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    if "id_token" in token:
        data = await remote.parse_id_token(request, token)
    else:
        remote.token = token
        data = await remote.userinfo(token=token)

    user_info = user_info_mapper(data)
    try:
        (
            org,
            user,
        ) = await organization.crud.create_org_and_user_from_registration(
            db, user_info
        )

        # we associate an internal agent to each user so they can
        # run verifications from our cloud. This is never exposed to users.
        await agent.crud.create_user_agent(
            org, user.id, internal=True  # type: ignore
        )

        return org, user
    except (
        account.errors.UserAlreadyExistError,
        organization.errors.OrgAlreadyExistError,
    ):
        async with SessionLocal() as db:
            user = await account.crud.get_user_by_openid(
                db, user_info  # type: ignore
            )
            orgs = await organization.crud.get_user_orgs(
                db, user.id  # type: ignore
            )

            org = orgs[0]
            org_id = org.id
            if not await agent.crud.get_user_internal_agent(
                db, org.id, user.id  # type: ignore
            ):
                await agent.crud.create_user_agent(
                    org, user.id, internal=True  # type: ignore
                )

            async with SessionLocal() as d:
                if not await series.crud.has_org_series(
                    d, org_id  # type: ignore
                ):
                    await series.crud.initialize_org_series(
                        org.id  # type: ignore
                    )

            xs = await execution.crud.get_executions_by_org(
                db, org.id, page=0, limit=1000  # type: ignore
            )

            for x in xs:
                exp_id = x.experiment_id
                exp = await experiment.crud.get_experiment(
                    db, exp_id  # type: ignore
                )
                if not await series.crud.has_experiment_series(
                    db, org.id, exp_id  # type: ignore
                ):
                    await series.crud.remove_experiment_series_data(
                        org.id, exp.definition  # type: ignore
                    )
                    await series.crud.initialize_experiment_series(
                        org.id, exp_id, exp.definition  # type: ignore
                    )

                await series.crud.remove_execution_series_data(
                    org.id,  # type: ignore
                    x.result,  # type: ignore
                )

                await series.crud.consume_journal_as_series(
                    org.id,  # type: ignore
                    exp_id,  # type: ignore
                    x.id,  # type: ignore
                    None,
                    x.result,  # type: ignore
                )

            return orgs[0], user
