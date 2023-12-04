import uuid
from datetime import datetime, timedelta

import pytest
from faker import Faker
from httpx import AsyncClient


@pytest.mark.anyio
async def test_create_snapshot(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201, response.json()
    snapshot = response.json()
    assert "id" in snapshot


@pytest.mark.anyio
async def test_cannot_get_invalid_snapshot(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/{str(uuid.uuid4())}",  # noqa
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.anyio
async def test_list_snapshots(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201, response.json()
    snapshot = response.json()

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
    )
    assert response.status_code == 200
    snapshots = response.json()

    assert snapshots["count"] == 1
    assert len(snapshots["items"]) == 1
    assert snapshots["items"][0]["id"] == snapshot["id"]


@pytest.mark.anyio
async def test_paginate_snapshots(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        params={"limit": 1},
    )
    assert response.status_code == 200, response.json()
    snapshots = response.json()

    assert snapshots["count"] == 3
    assert len(snapshots["items"]) == 1

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots?page=2",
        headers=headers,
    )
    assert response.status_code == 200
    snapshots = response.json()

    assert snapshots["count"] == 3
    assert len(snapshots["items"]) == 2


@pytest.mark.anyio
async def test_delete_snapshot(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201
    snapshot = response.json()
    snapshot_id = snapshot["id"]

    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/{snapshot_id}",
        headers=headers,
    )
    assert response.status_code == 200

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/{snapshot_id}",
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.anyio
async def test_cannot_get_snapshot_from_another_org(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201
    snapshot = response.json()

    response = await client.get(
        f"/api/v1/organization/{str(org['id'])}/snapshots/{snapshot['id']}",
        headers=headers,
    )
    assert response.status_code == 404

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/{snapshot['id']}",
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_cannot_delete_token_from_another_org(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "boom", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201
    snapshot = response.json()

    response = await client.delete(
        f"/api/v1/organization/{str(org['id'])}/snapshots/{snapshot['id']}",
        headers=headers,
    )
    assert response.status_code == 404

    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/{snapshot['id']}",
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_snapshot_page_must_be_positive_or_zero(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots?page=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_snapshot_limit_must_be_positive_or_zero(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots?limit=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_snapshot_limit_cannot_be_greater_than_10(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots?limit=20",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_get_latest_snapshot(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/agents",
        headers=headers,
    )
    assert response.status_code == 201
    agent = response.json()
    assert "id" in agent

    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "selector", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201, response.json()

    now = datetime.utcnow()

    # daft workaround for https://github.com/pydantic/pydantic/issues/6761
    # which leads to test failing on line 522 (asserting collect_end_date)
    if str(now.microsecond).endswith("0"):
        now = now + timedelta(microseconds=1)

    later = now + timedelta(minutes=1)

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots",
        headers=headers,
        json={
            "agent_id": agent["id"],
            "snapshot": {
                "provider": "gcp",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "cloudrun",
                            "name": "mysvc"
                        },
                        "spec": [{"argument_name": "selector", "type": "string", "value": "hey there"}],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201, response.json()

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/latest",
        headers=headers,
    )
    assert response.status_code == 200
    snapshot = response.json()
    assert snapshot["snapshot"]["collect_start_date"] == now.isoformat()
    assert snapshot["snapshot"]["collect_end_date"] == later.isoformat()

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/snapshots/current",
        headers=headers,
        params={
            "provider": "gcp",
            "resource_type": "cloudrun",
            "resource_name": "mysvc",
            "argname": "selector",
        },
    )
    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0] == "hey there"
