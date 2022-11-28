from datetime import datetime
from typing import Dict, List, Literal

from pydantic import UUID4, HttpUrl, SecretStr, validator

from app.schemas import BaseSchema

__all__ = ["Deployment", "DeploymentCreate", "Deployments"]
ALLOWED_DOMAINS = ("github.com",)


class DeploymentNoopDefinition(BaseSchema):
    type: Literal["noop"] = "noop"


class DeploymentGitHubDefinition(BaseSchema):
    type: Literal["github"] = "github"
    repo: HttpUrl | None
    name: str | None  # optional name of the GitHub environment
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


class DeploymentGCPCloudRunSecret(BaseSchema):
    env: str
    name: str
    version: str = "latest"


class DeploymentGCPCloudRunDefinition(BaseSchema):
    type: Literal["gcp_cloud_run"] = "gcp_cloud_run"
    image: str = "europe-west1-docker.pkg.dev/reliably-staging-project/chaostoolkit/chaostoolkit:full"  # noqa
    project_id: str
    location: str
    service_acount_name: SecretStr
    access_token: SecretStr | None
    vpc_connector: str | None
    encryption_key: SecretStr | None
    labels: Dict[str, str] | None
    env_vars: List[Dict[str, str]] | None
    secret_names: List[DeploymentGCPCloudRunSecret] | None

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class DeploymentReliablyCloudSecret(BaseSchema):
    env: str
    name: str
    version: str = "latest"


class DeploymentReliablyCloudDefinition(BaseSchema):
    type: Literal["reliably_cloud"] = "reliably_cloud"
    image: str = "europe-west1-docker.pkg.dev/reliably-staging-project/chaostoolkit/chaostoolkit:full"  # noqa
    location: str = "europe-west1"
    labels: Dict[str, str] | None
    env_vars: List[Dict[str, str]] | None
    secret_names: List[DeploymentReliablyCloudSecret] | None


class DeploymentBase(BaseSchema):  # pragma: no cover
    name: str
    definition: DeploymentGitHubDefinition | DeploymentGCPCloudRunDefinition | DeploymentReliablyCloudDefinition | DeploymentNoopDefinition  # noqa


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
