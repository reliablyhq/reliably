import pathlib
import tempfile
from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import UUID4, Field, HttpUrl, SecretBytes, SecretStr, validator

from reliably_app.config import get_settings
from reliably_app.crypto import decrypt, encrypt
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


class DeploymentContainerVolume(BaseSchema):
    bind: str
    mode: Literal["ro", "rw"] = "ro"

    class Config:
        json_encoders = {
            pathlib.Path: lambda v: str(v.absolute()),
        }


class DeploymentContainerDefinition(BaseSchema):
    type: Literal["container"] = "container"
    image: str
    working_dir: str = tempfile.gettempdir()
    volumes: Dict[pathlib.Path, DeploymentContainerVolume] | None = None

    @validator("volumes")
    def volumes_must_exist(  # type: ignore
        cls,  # type: ignore
        v: Dict[pathlib.Path, DeploymentContainerVolume] | None,
        **kwargs,  # type: ignore
    ) -> Dict[str, DeploymentContainerVolume] | None:
        if v is None:
            return None

        vols = {}
        for k, i in v.items():
            if not k.exists():
                raise ValueError(f"volume {k} does not exists on your host")
            vols[str(k.absolute())] = i
        return vols


class DeploymentPodManifest(BaseSchema):
    api_version: Literal["v1"] = Field("v1", alias="apiVersion")
    kind: Literal["Pod"] = "Pod"
    metadata: Dict[str, Any]
    spec: Dict[str, Any]


class DeploymentKubernetesJobDefinition(BaseSchema):
    type: Literal["k8s_job"] = "k8s_job"
    use_default_manifest: bool = True
    image: str | None = "reliably/job"
    namespace: str = "default"
    manifest: DeploymentPodManifest | None
    credentials: SecretBytes | None
    use_in_cluster_credentials: bool = False

    class Config:
        json_encoders = {
            SecretBytes: lambda v: v.get_secret_value() if v else None,
        }

    @validator("credentials")
    def encrypt_credentials(cls, v: SecretBytes | None) -> SecretBytes | None:
        if v is None:
            return None

        settings = get_settings()
        return SecretBytes(
            value=encrypt(  # type: ignore
                v.get_secret_value().decode("utf-8"), settings
            )
        )

    @property
    def clear_credentials(self) -> str | None:
        if not self.credentials:
            return None

        settings = get_settings()
        return decrypt(self.credentials.get_secret_value(), settings)


class DeploymentBase(BaseSchema):  # pragma: no cover
    name: str
    definition: DeploymentGitHubDefinition | DeploymentReliablyCloudDefinition | DeploymentCLIDefinition | DeploymentContainerDefinition | DeploymentKubernetesJobDefinition | DeploymentNoopDefinition  # noqa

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
