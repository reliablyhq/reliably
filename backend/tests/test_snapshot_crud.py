import uuid
from datetime import datetime, timedelta

import pytest
from faker import Faker

from reliably_app.database import SessionLocal
from reliably_app.snapshot import crud, schemas


@pytest.mark.anyio
async def test_get_snapshots_returns_nothing_when_no_snapshots_exist(
    stack_ready,
):
    org_id = uuid.uuid4()
    async with SessionLocal() as db:
        assert await crud.get_snapshots(db, org_id) == []


@pytest.mark.anyio
async def test_get_snapshots_return_all_snapshots(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    agent_id = str(uuid.uuid4())

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=60.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )

    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    async with SessionLocal() as db:
        snapshots = await crud.get_snapshots(db, org_id)

    assert len(snapshots) == 1
    assert snapshots[0].id == snapshot.id
    assert str(snapshots[0].org_id) == org_id


@pytest.mark.anyio
async def test_count_snapshots(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    agent_id = str(uuid.uuid4())

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=60.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )

    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    async with SessionLocal() as db:
        count = await crud.count_snapshots(db, org_id)

    assert count == 1


@pytest.mark.anyio
async def test_get_snapshot(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    agent_id = str(uuid.uuid4())

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=60.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )

    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    async with SessionLocal() as db:
        pl = await crud.get_snapshot(db, snapshot.id)

    assert pl.id == snapshot.id
    assert str(pl.org_id) == org_id


@pytest.mark.anyio
async def test_get_snapshot_returns_nothing_when_snapshot_not_found(
    stack_ready,
):
    async with SessionLocal() as db:
        assert await crud.get_snapshot(db, uuid.uuid4()) is None


@pytest.mark.anyio
async def test_delete_snapshot(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    agent_id = str(uuid.uuid4())

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=60.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )

    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    async with SessionLocal() as db:
        snapshot = await crud.get_snapshot(db, snapshot.id)
        assert snapshot is not None

    async with SessionLocal() as db:
        snapshots = await crud.get_snapshots(db, org_id)
        assert len(snapshots) == 1

    async with SessionLocal() as db:
        await crud.delete_snapshot(db, snapshot.id)

    async with SessionLocal() as db:
        snapshot = await crud.get_snapshot(db, snapshot.id)
        assert snapshot is None

    async with SessionLocal() as db:
        snapshots = await crud.get_snapshots(db, org_id)
        assert len(snapshots) == 0


@pytest.mark.anyio
async def test_does_snapshot_belong_to_org(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    agent_id = str(uuid.uuid4())

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=60.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )

    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    async with SessionLocal() as db:
        assert (
            await crud.does_snapshot_belong_to_org(db, org_id, snapshot.id)
            is True
        )

    async with SessionLocal() as db:
        assert (
            await crud.does_snapshot_belong_to_org(db, org_id, uuid.uuid4())
            is False
        )

    async with SessionLocal() as db:
        assert (
            await crud.does_snapshot_belong_to_org(
                db, uuid.uuid4(), snapshot.id
            )
            is False
        )


@pytest.mark.anyio
async def test_set_snapshot(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    agent_id = str(uuid.uuid4())

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=60.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )

    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    now = datetime.utcnow()

    # daft workaround for https://github.com/pydantic/pydantic/issues/6761
    # which leads to test failing on line 522 (asserting collect_end_date)
    if str(now.microsecond).endswith("0"):
        now = now + timedelta(microseconds=1)

    later = now + timedelta(seconds=50)

    pl = schemas.SnapshotState(
        provider="gcp",
        collect_start_date=now,
        collect_end_date=later,
        collect_duration=50.0,
        resources=[
            schemas.SnaphotResource(
                meta=schemas.SnaphotResourceMeta(
                    ref="1",
                    type="cloudrun",
                    name="mysvc"
                ),
                spec=[
                    schemas.SnapshotResourceItem(
                        argument_name="label_selector",
                        type="mapping",
                        value={"app": "mystuff"},
                    )
                ],
            )
        ],
    )
    async with SessionLocal() as db:
        snapshot = await crud.create_snapshot(db, org_id, user_id, agent_id, pl)
        assert snapshot.id is not None

    async with SessionLocal() as db:
        snapshot = await crud.get_latest_snapshot(db, org_id)
        assert snapshot.snapshot["provider"] == "gcp"
        assert snapshot.snapshot["collect_start_date"] == now.isoformat()
        assert snapshot.snapshot["collect_end_date"] == later.isoformat()
        assert snapshot.snapshot["collect_duration"] == 50.0

    async with SessionLocal() as db:
        snapshots = await crud.get_snapshot_item_values(
            db, org_id, "gcp", "cloudrun", "label_selector", "mysvc"
        )
        assert snapshots == [{"app": "mystuff"}]

    async with SessionLocal() as db:
        snapshots = await crud.get_snapshot_item_values(
            db, org_id, "gcp", "cloudrun", argument_name="label_selector"
        )
        assert snapshots == [{"app": "mystuff"}]
