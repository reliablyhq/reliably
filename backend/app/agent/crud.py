from typing import List, cast

import ujson
from pydantic import UUID4
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas

__all__ = [
    "does_agent_belong_to_org",
    "create_agent",
    "get_agent",
    "get_agents",
    "delete_agent",
    "count_agents",
    "get_agent_from_user",
]


async def create_agent(
    db: AsyncSession, org_id: UUID4, agent: schemas.AgentCreate
) -> models.Agent:
    name = f"agent-{agent.sub}"
    db_agent = models.Agent(
        org_id=org_id,
        name=name,
        user_id=str(agent.user_id),
        token_id=str(agent.token_id),
    )
    db.add(db_agent)
    await db.commit()

    return db_agent


async def count_agents(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Agent.id)).where(
                models.Agent.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_agent(db: AsyncSession, agent_id: UUID4) -> models.Agent | None:
    return cast(models.Agent, await db.get(models.Agent, str(agent_id)))


async def get_agents(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Agent]:
    results = await db.execute(
        select(models.Agent)
        .where(models.Agent.org_id == str(org_id))
        .order_by(models.Agent.name)
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_agent(db: AsyncSession, agent_id: UUID4) -> None:
    await db.execute(
        delete(models.Agent).where(models.Agent.id == str(agent_id))
    )
    await db.commit()


async def does_agent_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    agent_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Agent)
        .where(models.Agent.id == str(agent_id))
        .where(models.Agent.org_id == str(org_id))
    )
    return result.scalar() is not None


async def set_state(
    db: AsyncSession, agent_id: UUID4, state: schemas.AgentState
) -> None:
    q = (
        update(models.Agent)
        .where(models.Agent.id == str(agent_id))
        .values(state=ujson.loads(state.json()))
    )

    await db.execute(q)
    await db.commit()


async def get_agent_from_user(
    db: AsyncSession, org_id: UUID4, user_id: UUID4
) -> models.Agent | None:
    result = await db.execute(
        select(models.Agent)
        .where(models.Agent.org_id == str(org_id))
        .where(models.Agent.user_id == str(user_id))
    )

    return result.scalars().first()
