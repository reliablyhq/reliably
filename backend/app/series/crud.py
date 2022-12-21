import logging
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Dict, List, cast

from pydantic import UUID4
from sqlalchemy import asc
from sqlalchemy import cast as sa_cast
from sqlalchemy import delete, desc, func, literal_column, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified

from app.database import SessionLocal

from . import models

__all__ = [
    "consume_journal_as_series",
    "get_series_by_kind",
    "initialize_org_series",
    "initialize_experiment_series",
    "transform_series",
    "has_org_series",
    "delete_experiment_series",
]
logger = logging.getLogger()


async def get_series_by_kind(
    db: AsyncSession,
    org_id: UUID4,
    kind: str,
    exp_id: UUID4 | None = None,
    limit: int = 100,
    page: int = 0,
) -> models.Series | None:
    q = select(models.Series).where(models.Series.org_id == str(org_id))
    q = q.where(models.Series.kind == kind)

    if exp_id:
        q = q.where(models.Series.experiment_id == str(exp_id))

    if kind == "exp-executions-as-series":
        q = q.where(
            func.jsonb_path_query_array(
                sa_cast(models.Series.data, JSONB),
                literal_column(f"'$[{limit*page} to {(limit*page)+page}]'"),
                sa_cast({}, JSONB),  # type: ignore
            )
        )

    q = q.order_by(asc(models.Series.created_date)).limit(1)

    return (await db.execute(q)).scalars().first()


async def initialize_org_series(org_id: UUID4) -> None:
    async with SessionLocal() as db:
        db.add(
            models.Series(
                kind="org-executions-dist-per-day",
                org_id=org_id,
                experiment_id=None,
                execution_id=None,
                plan_id=None,
                data=[],
            )
        )

        await db.commit()


async def has_org_series(db: AsyncSession, org_id: UUID4) -> bool:
    q = select(models.Series.id).where(models.Series.org_id == str(org_id))
    q = q.limit(1)

    return (await db.execute(q)).scalars().first() is not None


async def has_experiment_series(
    db: AsyncSession, org_id: UUID4, exp_id: UUID4
) -> bool:
    q = select(models.Series.id)
    q = q.where(models.Series.org_id == str(org_id))
    q = q.where(models.Series.experiment_id == str(exp_id))
    q = q.limit(1)

    return (await db.execute(q)).scalars().first() is not None


async def delete_org_series(db: AsyncSession, org_id: UUID4) -> None:
    q = delete(models.Series)
    q = q.where(models.Series.org_id == str(org_id))

    await db.execute(q)
    await db.commit()


async def delete_experiment_series(
    db: AsyncSession, org_id: UUID4, exp_id: UUID4
) -> None:
    q = delete(models.Series)
    q = q.where(models.Series.org_id == str(org_id))
    q = q.where(models.Series.experiment_id == str(exp_id))

    await db.execute(q)
    await db.commit()


async def initialize_experiment_series(
    org_id: UUID4, exp_id: UUID4, experiment: Dict[str, Any]
) -> None:
    async with SessionLocal() as db:
        db.add(
            models.Series(
                kind="exp-executions-dist-per-day",
                org_id=org_id,
                experiment_id=exp_id,
                execution_id=None,
                plan_id=None,
                data=[],
            )
        )

        series = []
        ssh_probes = experiment.get("steady-state-hypothesis", {}).get(
            "probes", []
        )
        for p in ssh_probes:
            series.append(
                {
                    "name": p["name"],
                    "kind": p["type"],
                    "loc": "ssh-before",
                    "data": [],
                }
            )

            series.append(
                {
                    "name": p["name"],
                    "kind": p["type"],
                    "loc": "ssh-during",
                    "data": [],
                }
            )

        for p in experiment.get("method", []):
            series.append(
                {
                    "name": p["name"],
                    "kind": p["type"],
                    "loc": "method",
                    "data": [],
                }
            )

        for p in ssh_probes:
            series.append(
                {
                    "name": p["name"],
                    "kind": p["type"],
                    "loc": "ssh-after",
                    "data": [],
                }
            )

        for p in experiment.get("rollbacks", []):
            series.append(
                {
                    "name": p["name"],
                    "kind": p["type"],
                    "loc": "rollback",
                    "data": [],
                }
            )

        db.add(
            models.Series(
                kind="exp-executions-per-activity",
                org_id=org_id,
                experiment_id=exp_id,
                execution_id=None,
                plan_id=None,
                data=[],
            )
        )

        db.add(
            models.Series(
                kind="exp-executions-as-series",
                org_id=org_id,
                experiment_id=exp_id,
                execution_id=None,
                plan_id=None,
                data=[],
            )
        )

        await db.commit()


async def consume_journal_as_series(
    org_id: UUID4,
    exp_id: UUID4,
    exec_id: UUID4,
    plan_id: UUID4 | None,
    journal: Dict[str, Any],
) -> None:
    start_date = journal.get("start")
    if not start_date:
        logger.warn(
            f"Execution '{exec_id}' is missing a `start` field in in its "
            f"journal: {journal}"
        )
        return None

    journal_dt = datetime.strptime(
        start_date, "%Y-%m-%dT%H:%M:%S.%f"  # type: ignore
    )
    journal_dt = journal_dt.replace(tzinfo=timezone.utc)
    journal_dt_ts = journal_dt.timestamp()
    the_day = journal_dt.date().isoformat()

    async with SessionLocal() as db:
        r = (
            (
                await db.execute(
                    select(models.Series)
                    .where(models.Series.org_id == str(org_id))
                    .where(models.Series.kind == "org-executions-dist-per-day")
                    .order_by(desc(models.Series.created_date))
                    .limit(1)
                    .with_for_update()
                )
            )
            .scalars()
            .first()
        )

        if r:
            for item in r.data:
                if the_day in item["day"]:
                    item["value"] = item["value"] + 1
                    break
            else:
                r.data.append({"day": the_day, "value": 1})

            # tell SA that we changed something
            flag_modified(r, "data")

            await db.commit()

    async with SessionLocal() as db:
        r = (
            (
                await db.execute(
                    select(models.Series)
                    .where(models.Series.org_id == str(org_id))
                    .where(models.Series.experiment_id == str(exp_id))
                    .where(models.Series.kind == "exp-executions-dist-per-day")
                    .order_by(desc(models.Series.created_date))
                    .limit(1)
                    .with_for_update()
                )
            )
            .scalars()
            .first()
        )

        if r:
            for item in r.data:
                if the_day in item["day"]:
                    item["value"] = item["value"] + 1
                    break
            else:
                r.data.append({"day": the_day, "value": 1})

            # tell SA that we changed something
            flag_modified(r, "data")

            await db.commit()

    async with SessionLocal() as db:
        r = (
            (
                await db.execute(
                    select(models.Series)
                    .where(models.Series.org_id == str(org_id))
                    .where(models.Series.experiment_id == str(exp_id))
                    .where(models.Series.kind == "exp-executions-per-activity")
                    .order_by(desc(models.Series.created_date))
                    .limit(1)
                    .with_for_update()
                )
            )
            .scalars()
            .first()
        )

        if r:
            r.data.append(add_activities(journal, exec_id, journal_dt_ts))

            # tell SA that we changed something
            flag_modified(r, "data")

            await db.commit()

    async with SessionLocal() as db:
        r = (
            (
                await db.execute(
                    select(models.Series)
                    .where(models.Series.org_id == str(org_id))
                    .where(models.Series.experiment_id == str(exp_id))
                    .where(models.Series.kind == "exp-executions-as-series")
                    .order_by(desc(models.Series.created_date))
                    .limit(1)
                    .with_for_update()
                )
            )
            .scalars()
            .first()
        )

        if r:
            r.data.append(
                add_activities_duration(journal, exec_id, journal_dt_ts)
            )

            # tell SA that we changed something
            flag_modified(r, "data")

            await db.commit()

    return None


def add_activities(
    journal: Dict[str, Any], exec_id: UUID4, journal_dt_ts: float
) -> Dict[str, Any]:
    activities: Dict[str, List[Any]] = {
        "ssh-before": [],
        "ssh-during": [],
        "ssh-after": [],
        "method": [],
        "rollback": [],
    }

    series: Dict[str, Any] = {
        "id": str(exec_id),
        "ts": journal_dt_ts,
        "data": {"max_activities": 0, "activities": []},
    }

    ssh = journal.get("steady_states", {})
    activities["ssh-before"].extend((ssh.get("before") or {}).get("probes", []))
    activities["ssh-after"].extend((ssh.get("after") or {}).get("probes", []))
    activities["method"].extend(journal.get("run", []))
    activities["rollback"].extend(journal.get("rollbacks", []))

    data = []
    for loc in activities:
        for activity in activities[loc]:
            data.append(
                {
                    "name": activity["activity"]["name"],
                    "kind": activity["activity"]["type"],
                    "start": to_utc_timestamp(activity["start"]),
                    "end": to_utc_timestamp(activity["end"]),
                    "status": activity["status"],
                    "loc": loc,
                    "value": activity["duration"],
                }
            )

    series["data"]["max_activities"] = max(
        series["data"]["max_activities"], len(data)
    )
    series["data"]["activities"] = sorted(data, key=lambda a: a["start"])

    return series


def add_activities_duration(
    journal: Dict[str, Any], exec_id: UUID4, journal_dt_ts: float
) -> Dict[str, Any]:
    activities = {}
    x = journal.get("experiment", {})
    ssh = x.get("steady-state-hypothesis", {})
    activities["ssh-before"] = ssh.get("probes", [])
    activities["method"] = x.get("method", [])
    activities["ssh-after"] = ssh.get("probes", [])
    activities["rollback"] = x.get("rollbacks", [])

    items = []
    for loc in activities:
        for activity in activities[loc]:
            item = {
                "name": activity["name"],
                "kind": activity["type"],
                "loc": loc,
                "data": [None],
            }
            items.append(item)

    activities = {
        "ssh-before": [],
        "method": [],
        "ssh-after": [],
        "rollback": [],
    }

    ssh = journal.get("steady_states", {})
    activities["ssh-before"].extend((ssh.get("before") or {}).get("probes", []))
    activities["method"].extend(journal.get("run", []))
    activities["ssh-after"].extend((ssh.get("after") or {}).get("probes", []))
    activities["rollback"].extend(journal.get("rollbacks", []))

    index = 0
    for loc in ("ssh-before", "method", "ssh-after", "rollback"):
        for activity in activities[loc]:
            item = items[index]
            item["data"][0] = activity["duration"]

            index = index + 1

    series = {"id": str(exec_id), "ts": journal_dt_ts, "data": items}

    return series


def to_utc_timestamp(ts: str) -> float:
    return (
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%f")
        .replace(tzinfo=timezone.utc)
        .timestamp()
    )


def transform_series(series: models.Series) -> Dict[str, Any]:
    s: Dict[str, Any] = {"x": [{"data": []}], "series": []}
    results = cast(List, series.data)
    num_results = len(results)

    by_locs = {}
    collated = []
    for loc in ("ssh-before", "method", "ssh-after", "rollback"):
        global_loc = {
            "name": loc,
            "data": [None] * num_results,
            "stack": "aggregate",
        }
        by_locs[loc] = global_loc
        collated.append(global_loc)

    for j, r in enumerate(results):
        collated_durations: Dict[str, int | None] = {
            "ssh-before": None,
            "ssh-after": None,
            "method": None,
            "rollback": None,
        }

        s["x"][0]["data"].append(r["id"])
        for i, d in enumerate(r["data"]):
            try:
                serie = s["series"][i]
                serie["data"].append(d["data"][0])
            except IndexError:
                serie = deepcopy(d)
                serie["stack"] = "breakdown"
                s["series"].append(serie)

            c = collated_durations[serie["loc"]] or 0
            collated_durations[serie["loc"]] = c + d["data"][0]

        for loc in collated_durations:
            by_locs[loc]["data"][j] = collated_durations[loc]  # type: ignore

    s["series"].extend(collated)
    return s
