from datetime import datetime
from typing import List, Literal

from pydantic import UUID4, Field, HttpUrl, SecretStr, validator

from reliably_app.config import get_settings
from reliably_app.schemas import BaseSchema

__all__ = ["Deployment", "DeploymentCreate", "Deployments"]
ALLOWED_DOMAINS = ("github.com",)


def get_cloud_job_image() -> str:
    settings = get_settings()
    return settings.JOB_CONTAINER_IMAGE


class DeploymentNoopDefinition(BaseSchema):
    type: Literal["noop"] = "noop"


class DeploymentGitHubDefinition(BaseSchema):
    type: Literal["github"] = "github"
    repo: HttpUrl | None
    token: SecretStr | None  # optional GH token when launched without agent
    username: str | None  # optional GH username when launched without agent
    ref: str = "main"  # optional GH branch ref when launched without agent
    base_dir: str = "plans"

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }

    @validator("repo")
    def allowed_domains(cls, v: HttpUrl, **kwargs) -> HttpUrl:  # type: ignore
        if v.host not in ALLOWED_DOMAINS:
            raise ValueError("not a github.com URL")
        return v


class DeploymentReliablyCloudSecret(BaseSchema):
    env: str
    name: str
    version: str = "latest"


class DeploymentReliablyCloudDefinition(BaseSchema):
    type: Literal["reliably_cloud"] = "reliably_cloud"
    image: str = Field(default_factory=get_cloud_job_image)
    location: str = "europe-west1"


class DeploymentCLIDefinition(BaseSchema):
    type: Literal["reliably_cli"] = "reliably_cli"


class DeploymentBase(BaseSchema):  # pragma: no cover
    name: str
    definition: DeploymentGitHubDefinition | DeploymentReliablyCloudDefinition | DeploymentCLIDefinition | DeploymentNoopDefinition  # noqa

    class Config:
        smart_union = True


class Deployment(DeploymentBase):
    id: UUID4
    org_id: UUID4
    created_date: datetime

    class Config:
        orm_mode = True
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class DeploymentCreate(DeploymentBase):
    pass


class Deployments(BaseSchema):
    count: int
    items: List[Deployment]
