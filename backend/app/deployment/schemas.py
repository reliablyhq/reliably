from datetime import datetime
from typing import List, Literal

from pydantic import UUID4, HttpUrl, SecretStr, validator

from app.schemas import BaseSchema

__all__ = ["Deployment", "DeploymentCreate", "Deployments"]
ALLOWED_DOMAINS = ("github.com",)


class DeploymentNoopDefinition(BaseSchema):
    type: Literal["noop"] = "noop"


class DeploymentGitHubDefinition(BaseSchema):
    type: Literal["github"] = "github"
    repo: HttpUrl
    name: str | None  # optional name of the GitHub deployment
    token: SecretStr

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }

    @validator("repo")
    def allowed_domains(cls, v: HttpUrl, **kwargs) -> HttpUrl:  # type: ignore
        if v.host not in ALLOWED_DOMAINS:
            raise ValueError("not a github.com URL")
        return v


class DeploymentBase(BaseSchema):  # pragma: no cover
    name: str
    definition: DeploymentGitHubDefinition | DeploymentNoopDefinition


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
