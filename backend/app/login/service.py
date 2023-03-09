import logging
from base64 import b64decode, b64encode
from typing import Callable, Dict, Tuple
from urllib.parse import urlencode

from authlib.integrations.starlette_client import StarletteOAuth2App
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from opentelemetry.trace.status import StatusCode
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app import account, agent, billing, campaign, organization
from app.database import SessionLocal
from app.dependencies.billing import must_be_within_billing_limits
from app.dependencies.database import get_db
from app.observability import span

from . import crud, oauth
from .providers.github import GitHub, map_userinfo as map_github_user_info
from .providers.google import Google, map_userinfo as map_google_user_info

router = APIRouter(prefix="/login")
OAUTH_PROVIDERS = {"github": GitHub, "google": Google}
logger = logging.getLogger()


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
    with span(f"login-with-{provider}") as s:
        if provider not in OAUTH_PROVIDERS:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        client = oauth.create_client(provider)
        if client is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        s.set_attribute("auth_provider", provider)

        state: Dict[str, str] = {}

        join_hash = request.query_params.get("join")
        if join_hash:
            state["join_hash"] = join_hash

        redirect_to = request.query_params.get("redirect_to")
        plan = request.query_params.get("plan")

        if redirect_to and plan in ("start", "scale"):
            state["redirect_to"] = redirect_to
            state["plan"] = plan

        async with SessionLocal() as db:
            flow = await crud.create_auth_flow(db, provider, state)
            state_hash = str(flow.nonce)

        redirect_uri = request.url_for(f"auth_with_{provider}")
        response = await client.authorize_redirect(
            request,
            redirect_uri=redirect_uri,
            state=b64encode(state_hash.encode("utf-8")).decode("utf-8"),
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
    state: str,
    background_tasks: BackgroundTasks,
    id_token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> str:
    return await auth_with_provider(
        "github",
        oauth.github,
        map_github_user_info,
        request,
        code,
        state,
        background_tasks,
        id_token,
        db,
    )


@router.get(
    "/with/google/authorized",
    response_class=RedirectResponse,
    status_code=status.HTTP_302_FOUND,
    description="Redirected to the authenticated page from Google",
    tags=["Auth"],
    summary="Redirect to an authenticated page",
)
async def auth_with_google(
    request: Request,
    code: str,
    state: str,
    background_tasks: BackgroundTasks,
    id_token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> str:
    return await auth_with_provider(
        "google",
        oauth.google,
        map_google_user_info,
        request,
        code,
        state,
        background_tasks,
        id_token,
        db,
    )


async def auth_with_provider(
    provider: str,
    remote: StarletteOAuth2App,
    user_info_mapper: Callable,
    request: Request,
    code: str,
    state: str,
    background_tasks: BackgroundTasks,
    id_token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> str:
    with span(f"login-auth-with-{provider}") as s:
        s.set_attribute("auth_provider", provider)

        if not state:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            nonce: str = b64decode(state.encode("utf-8")).decode("utf-8")
        except Exception:
            logger.warning("Failed to parse OAuth state", exc_info=True)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        async with SessionLocal() as d:
            flow = await crud.get_auth_flow(d, provider, nonce)

            if not flow:
                logger.warning("Using an invalid flow state")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

            await crud.disable_auth_flow(d, flow.id)  # type: ignore

        state_data = flow.state

        invite_failed: bool = True
        invite: organization.models.OrganizationInvitation | None = None
        invite_org: organization.models.Organization | None = None
        if state_data and isinstance(state_data, dict):
            invite_hash = state_data.get("join_hash")
            if invite_hash:
                invite = await organization.crud.get_invitation_by_link_hash(
                    db, invite_hash.encode("utf-8")
                )
                if invite:
                    invite_org = await organization.crud.get_org(
                        db, invite.org_id  # type: ignore
                    )

        # only accept to add user to org (from invitation) when limits allow
        if invite and invite_org:
            try:
                await must_be_within_billing_limits(
                    "organization.members.add", invite_org
                )
            except HTTPException as x:
                if x.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
                    logger.info(
                        f"Trying to join org {invite_org.id} but no seats left"
                    )
                    invite = invite_org = None
                    invite_failed = True
        elif invite and not invite_org:
            invite_failed = True

        org, user = await auth_with(
            request,
            remote,
            user_info_mapper,
            background_tasks,
            code,
            invite,
            invite_org,
            id_token,
            db,
        )

        s.set_attribute("user_id", str(user.id))
        s.set_attribute("username", str(user.username))

        qs = {"context": str(org.id)}
        redirect_to = state_data.get("redirect_to")
        plan = state_data.get("plan")
        if redirect_to and plan in ("start", "scale"):
            qs["redirect_to"] = redirect_to
            qs["plan"] = plan

        if invite:
            qs["join"] = "failed" if invite_failed else "success"

        if invite_org:
            qs["org"] = str(invite_org.name)
            qs["orgid"] = str(invite_org.id)

        q = urlencode(qs)

        request.session["user"] = str(user.id)  # type: ignore

        return f"/authorized?{q}"


async def auth_with(
    request: Request,
    remote: StarletteOAuth2App,
    user_info_mapper: Callable,
    background_tasks: BackgroundTasks,
    code: str,
    invite: organization.models.OrganizationInvitation | None = None,
    invite_org: organization.models.Organization | None = None,
    id_token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> Tuple[organization.models.Organization, account.models.User]:
    with span("login-auth-with") as s:
        if code:
            token = await remote.authorize_access_token(request)
            if id_token:
                token["id_token"] = id_token
        elif id_token:
            token = {"id_token": id_token}
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

        if "id_token" in token:
            data = await remote.parse_id_token(token, None)
        else:
            remote.token = token
            data = await remote.userinfo(token=token)

        user_info = user_info_mapper(data)

        async with SessionLocal() as d:
            if await account.crud.get_user_by_openid(d, user_info) is None:
                with span("register-user-and-org") as z:
                    try:
                        (
                            org,
                            user,
                        ) = await organization.crud.create_org_and_user_from_registration(  # noqa
                            db, user_info
                        )

                        # we associate an internal agent to each user so they
                        # can run verifications from our cloud.
                        # This is never exposed to users.
                        with span("login-create-agent") as p:
                            agt = await agent.crud.create_user_agent(
                                org, user.id, internal=True  # type: ignore
                            )
                            p.set_attribute("agent_id", str(agt.id))

                        s.set_attribute("new_user", True)
                        s.set_attribute("new_org", True)

                        background_tasks.add_task(
                            organization.tasks.create_cloud_resources, org
                        )

                        if user.email and data.get("family_name"):
                            background_tasks.add_task(
                                campaign.register_contact,
                                str(user.id),
                                str(user.email),
                                data["given_name"],
                                data["family_name"],
                            )

                        async with SessionLocal() as session:
                            await billing.crud.create_plan(
                                session,
                                billing.schemas.BillingPlanCreate(
                                    org_id=org.id,  # type: ignore
                                    active=True,
                                    definition=billing.schemas.BillingPlanDefinition(
                                        name="free",
                                        limits=billing.schemas.BillingFreePlanLimits(),
                                    ),
                                ),
                            )

                        if invite and invite_org:
                            attrs = {
                                "user_id": str(user.id),
                                "invite_id": str(invite.id),
                                "invite_org_id": str(invite_org.id),
                            }
                            with span(
                                "invite-user-during-login", attributes=attrs
                            ):
                                async with SessionLocal() as d:
                                    await organization.crud.add_user(
                                        d, invite_org, user
                                    )
                                    async with SessionLocal() as p:
                                        await organization.crud.update_users_count(  # noqa
                                            p, invite_org.id  # type: ignore
                                        )

                                    with span("invite-create-agent") as p:
                                        agt = (
                                            await agent.crud.create_user_agent(
                                                invite_org,
                                                user.id,  # type: ignore
                                                internal=True,
                                            )
                                        )
                                        p.set_attribute("agent_id", str(agt.id))

                        return org, user
                    except account.errors.UserAlreadyExistError:
                        z.set_status(StatusCode.ERROR, "user already exists")
                        logger.error(
                            "user could not be created because it already "
                            "exists with that name but with a different openid "
                            "identifier"
                        )
                        raise HTTPException(
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                        )
                    except organization.errors.OrgAlreadyExistError:
                        z.set_status(StatusCode.ERROR, "org already exists")
                        logger.error(
                            "org could not be created because it already "
                            "exists with that name but with a different openid "
                            "identifier"
                        )
                        raise HTTPException(
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                        )

            s.set_attribute("new_user", False)
            s.set_attribute("new_org", False)

            with span("login-auth-with-user"):
                async with SessionLocal() as db:
                    user = await account.crud.get_user_by_openid(
                        db, user_info  # type: ignore
                    )
                    orgs = await organization.crud.get_user_orgs(
                        db, user.id  # type: ignore
                    )

                    org = orgs[0]

                    if invite and invite_org:
                        attrs = {
                            "user_id": str(user.id),
                            "invite_id": str(invite.id),
                            "invite_org_id": str(invite_org.id),
                        }
                        with span("invite-user-during-login", attributes=attrs):
                            async with SessionLocal() as d:
                                if (
                                    await organization.crud.does_user_belong_to_org(  # noqa
                                        d, invite_org.id, user.id  # type: ignore  # noqa
                                    )
                                    is False
                                ):
                                    await organization.crud.add_user(
                                        d, invite_org, user
                                    )
                                    async with SessionLocal() as p:
                                        await organization.crud.update_users_count(  # noqa
                                            p, invite_org.id  # type: ignore
                                        )
                                    with span("invite-create-agent") as p:
                                        agt = (
                                            await agent.crud.create_user_agent(
                                                invite_org,
                                                user.id,  # type: ignore
                                                internal=True,
                                            )
                                        )
                                        p.set_attribute("agent_id", str(agt.id))

                    return orgs[0], user
