from datetime import datetime
from typing import List, Literal

from pydantic import UUID4, HttpUrl, SecretStr

from app.schemas import BaseSchema

__all__ = ["Deployment", "DeploymentCreate", "Deployments"]


class DeploymentGitHubDefinition(BaseSchema):
    type: Literal["github"] = "github"
    repo: HttpUrl
    name: str  # name of the GitHub deployment
    username: str
    token: SecretStr

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class DeploymentBase(BaseSchema):  # pragma: no cover
    name: str
    definition: DeploymentGitHubDefinition


class Deployment(DeploymentBase):
    id: UUID4
    org_id: UUID4
    created_date: datetime

    class Config:
        orm_mode = True


class DeploymentCreate(DeploymentBase):
    pass


class Deployments(BaseSchema):
    count: int
    items: List[Deployment]
