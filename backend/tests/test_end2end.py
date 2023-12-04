from copy import deepcopy
from datetime import datetime, timedelta
from typing import Any, Dict

import pytest
from faker import Faker
from httpx import AsyncClient


@pytest.mark.anyio
async def test_experiment_generation(
    client: AsyncClient, authed: None, fake: Faker
):
    org = await create_org(client, authed, fake)
    org_id = org["id"]

    agent = await create_agent(client, authed, org_id)
    agent_id = agent["id"]

    await create_catalog(client, authed, org_id)
    await create_snapshot(client, authed, org_id, agent_id)

    experiment = await build_experiment_from_catalog_and_snapshot(
        client, authed, org_id
    )

    args = experiment["method"][0]["provider"]["arguments"]
    assert args["label_selector"] == {'age': '2', 'app': 'consumer'}

    await refresh_snapshot(client, authed, org_id, agent_id)
    experiment = await build_experiment_from_catalog_and_snapshot(
        client, authed, org_id

    )

    args = experiment["method"][0]["provider"]["arguments"]
    assert args["label_selector"] == {'age': '3', 'app': 'consumer'}


###############################################################################
# Helpers
###############################################################################
async def create_org(
    client: AsyncClient, authed: None, fake: Faker
) -> Dict[str, Any]:
    response = await client.post(
        "/api/v1/organization",
        json={"name": fake.company()},
        headers=auth_header(authed),
    )
    assert response.status_code == 201
    return response.json()


async def create_agent(
    client: AsyncClient, authed: None, org_id: str
) -> Dict[str, Any]:
    response = await client.post(
        f"/api/v1/organization/{org_id}/agents",
        headers=auth_header(authed),
    )
    assert response.status_code == 201
    return response.json()


async def create_catalog(
    client: AsyncClient, authed: None, org_id: str
) -> Dict[str, Any]:
    ITEM = {
        "metadata": {
            "name": "Terminate a pod at random",
            "labels": ["gcp", "gke"]
        },
        "spec": {
            "provider": "chaostoolkit",
            "type": "action",
            "schema": {
                "arguments": [
                        {
                            "name": "ns",
                            "title": "Pod namespace",
                            "default": "default",
                            "type": "string",
                            "help": "",
                            "placeholder": "",
                            "required": False,
                        },
                        {
                            "name": "label_selector",
                            "title": "Pod label selector",
                            "type": "string",
                            "help": "",
                            "placeholder": "",
                            "required": False,
                        },
                        {
                            "name": "name",
                            "title": "Name of the pod",
                            "type": "string",
                            "help": "",
                            "placeholder": "",
                            "required": False,
                        },
                        {
                            "name": "all",
                            "title": "Terminate all matching pods",
                            "type": "boolean",
                            "help": "",
                            "placeholder": "",
                            "default": False,
                            "required": False,
                        },
                        {
                            "name": "rand",
                            "title": "Pick n pods at random",
                            "type": "boolean",
                            "help": "",
                            "placeholder": "",
                            "default": True,
                            "required": False,
                        },
                        {
                            "name": "grace_period",
                            "title": "Termination grace period",
                            "type": "number",
                            "help": "",
                            "placeholder": "",
                            "default": -1,
                            "required": False,
                        },
                ]
            },
            "template": {
                "type": "action",
                "name": "terminate-pod",
                "provider": {
                    "type": "python",
                    "module": "chaosk8s.pod.actions",
                    "func": "terminate_pods",
                },
            },
        },
    }

    response = await client.post(
        f"/api/v1/organization/{org_id}/catalogs",
        headers=auth_header(authed),
        json=ITEM,
    )
    assert response.status_code == 201
    return response.json()


async def create_snapshot(
    client: AsyncClient, authed: None, org_id: str, agent_id: str
) -> Dict[str, Any]:
    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{org_id}/snapshots",
        headers=auth_header(authed),
        json={
            "agent_id": agent_id,
            "snapshot": {
                "provider": "kubernetes",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "pod",
                            "name": "mypod"
                        },
                        "spec": [
                            {
                                "argument_name": "label_selector",
                                "type": "mapping",
                                "value": {
                                    "app": "consumer",
                                    "age": "2"
                                },
                            }
                        ],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201, response.json()
    return response.json()


async def refresh_snapshot(
    client: AsyncClient, authed: None, org_id: str, agent_id: str
) -> Dict[str, Any]:
    now = datetime.utcnow()
    later = now + timedelta(minutes=1)
    response = await client.post(
        f"/api/v1/organization/{org_id}/snapshots",
        headers=auth_header(authed),
        json={
            "agent_id": agent_id,
            "snapshot": {
                "provider": "kubernetes",
                "collect_start_date": now.isoformat(),
                "collect_end_date": later.isoformat(),
                "collect_duration": 60.0,
                "resources": [
                    {
                        "meta": {
                            "ref": "1",
                            "type": "pod",
                            "name": "mypod"
                        },
                        "spec": [
                            {
                                "argument_name": "label_selector",
                                "type": "mapping",
                                "value": {
                                    "app": "consumer",
                                    "age": "3"
                                },
                            }
                        ],
                    }
                ],
            },
        },
    )
    assert response.status_code == 201, response.json()
    return response.json()


async def get_most_recent_snapshot_values(
    client: AsyncClient, authed: None, org_id: str
) -> Dict[str, Any]:
    response = await client.get(
        f"/api/v1/organization/{org_id}/snapshots/current",
        headers=auth_header(authed),
        params={
            "provider": "kubernetes",
            "resource_type": "pod",
            "argname": "label_selector",
        },
    )
    assert response.status_code == 200
    return response.json()


async def build_experiment_from_catalog_and_snapshot(
    client: AsyncClient, authed: None, org_id: str
) -> Dict[str, Any]:
    response = await client.get(
        f"/api/v1/organization/{org_id}/catalogs/by/labels",
        params={"labels": ["gcp", "gke"]},
        headers=auth_header(authed),
    )
    assert response.status_code == 200
    items = response.json()

    action = items[0]
    template = deepcopy(action["manifest"]["spec"]["template"])

    values = await get_most_recent_snapshot_values(client, authed, org_id)

    template["provider"]["arguments"] = {"label_selector": values[0]}

    return {
        "title": "Terminate a random pod",
        "description": "n/a",
        "method": [template],
    }


def auth_header(authed: None) -> Dict[str, str]:
    _, _, authed_token = authed
    return {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}
