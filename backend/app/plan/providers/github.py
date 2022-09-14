import asyncio
import logging
from typing import Tuple, cast

import httpx
import ujson

from app import deployment
from app.database import SessionLocal

from .. import crud, errors, schemas

__all__ = ["execute_plan"]


logger = logging.getLogger(__name__)
BASE_URL = "https://api.github.com"
ACTION = """name: Run Reliably Experiment

on:
  push:
    paths:
      - "experiments/{ref}/**"
    branches:
    - main

jobs:
  run-experiment:
    runs-on: ubuntu-latest
    environment: myenv
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip setuptools wheel
        pip install chaostoolkit
    - name: Run experiment
      run : |
        chaos run experiments/{ref}/experiment.json
"""


async def execute_plan(
    plan: schemas.Plan, dep: deployment.schemas.Deployment
) -> None:
    owner, repo, token = get_github_info_from_deployment(dep)

    ref = plan.ref
    experiment = await get_experiment(plan)

    async with httpx.AsyncClient() as client:
        client.base_url = httpx.URL(BASE_URL)
        client.headers = httpx.Headers(
            {
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
            }
        )

        try:
            await push(client, owner, repo, ref, experiment)
        except RuntimeError as r:
            async with SessionLocal() as db:
                await crud.set_status(
                    db, plan.id, schemas.PlanStatus.creation_error, str(r)
                )

            raise errors.PlanFailedError(str(plan.id), str(r)) from r
        else:
            async with SessionLocal() as db:
                await crud.set_status(db, plan.id, schemas.PlanStatus.created)


###############################################################################
# Private functions
###############################################################################
async def make_tree(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
    last_commit_sha: str,
    ref: str,
    experiment: str,
) -> str:
    action = ACTION.replace("{ref}", ref)
    experiment = experiment.replace("{ref}", ref)

    response = await client.post(
        f"/repos/{owner}/{repo}/git/trees",
        json={
            "base_tree": last_commit_sha,
            "tree": [
                {
                    "path": f".github/workflows/action-{ref}.yaml",
                    "mode": "100644",
                    "type": "blob",
                    "content": action,
                },
                {
                    "path": f"experiments/{ref}/experiment.json",
                    "mode": "100644",
                    "type": "blob",
                    "content": experiment,
                },
            ],
        },
    )
    if response.status_code > 399:
        raise RuntimeError(
            f"failed to create a git tree on repository: {owner}/{repo} =>"
            f" {response.json()}"
        )

    return response.json()["sha"]


async def get_last_sha(client: httpx.AsyncClient, owner: str, repo: str) -> str:
    response = await client.get(f"/repos/{owner}/{repo}/git/refs/heads/main")
    if response.status_code > 399:
        raise RuntimeError(
            f"failed to get latest sha on repository: {owner}/{repo} =>"
            f" {response.json()}"
        )
    return response.json()["object"]["sha"]


async def make_commit(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
    ref: str,
    experiment: str,
) -> str:
    last_commit_sha = await get_last_sha(client, owner, repo)
    tree_sha = await make_tree(
        client, owner, repo, last_commit_sha, ref, experiment
    )

    response = await client.post(
        f"/repos/{owner}/{repo}/git/commits",
        json={
            "message": "hello",
            "parents": [last_commit_sha],
            "tree": tree_sha,
        },
    )
    if response.status_code > 399:
        raise RuntimeError(
            f"failed to create commit on repository: {owner}/{repo} =>"
            f" {response.json()}"
        )

    return response.json()["sha"]


async def push(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
    ref: str,
    experiment: str,
) -> None:
    sha = await make_commit(client, owner, repo, ref, experiment)
    response = await client.post(
        f"/repos/{owner}/{repo}/git/refs/heads/main",
        json={"ref": "refs/heads/main", "sha": sha},
    )
    if response.status_code > 399:
        raise RuntimeError(
            f"failed to push commit on repository: {owner}/{repo} =>"
            f" {response.json()}"
        )


def get_github_info_from_deployment(
    dep: deployment.schemas.Deployment,
) -> Tuple[str, str, str]:
    definition = cast(
        deployment.schemas.DeploymentGitHubDefinition, dep.definition
    )
    owner, repo = definition.repo.path.strip("/").split("/", 1)  # type: ignore
    return (owner, repo, definition.token.get_secret_value())


async def get_experiment(plan: schemas.Plan) -> str:  # noqa
    await asyncio.sleep(0.001)
    return ujson.dumps(
        {
            "title": "hey",
            "description": "n/a",
            "extensions": [{"name": "reliably", "plan": {"ref": "{ref}"}}],
            "method": [
                {
                    "type": "action",
                    "name": "say-hello",
                    "provider": {
                        "type": "process",
                        "path": "echo",
                        "arguments": "hello there",
                    },
                }
            ],
        }
    )
