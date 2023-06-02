from datetime import datetime
from pathlib import Path
from typing import List

from pydantic import UUID4, SecretStr, validator

from reliably_app.schemas import BaseSchema

__all__ = [
    "EnvironmentSecret",
    "EnvironmentSecrets",
    "Environment",
    "EnvironmentCreate",
    "Environments",
    "EnvironmentClear",
]


class EnvironmentVar(BaseSchema):
    var_name: str
    value: str


class EnvironmentVars(BaseSchema):
    __root__: List[EnvironmentVar]


class EnvironmentSecret(BaseSchema):
    key: str
    var_name: str
    value: SecretStr

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class EnvironmentSecretAsFile(BaseSchema):
    key: str
    value: SecretStr
    path: str

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }

    @validator("path")
    def path_is_compliant(cls, v: str, **kwargs) -> str:  # type: ignore
        if not v.startswith("/"):
            raise ValueError("secret path must start with a forward slash")
        return v

    @property
    def mount(self) -> str:
        return str(Path(self.path).parent)

    @property
    def file(self) -> str:
        return str(Path(self.path).name)


class EnvironmentSecrets(BaseSchema):
    __root__: List[EnvironmentSecretAsFile | EnvironmentSecret]

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class EnvironmentBase(BaseSchema):
    name: str
    envvars: EnvironmentVars
    secrets: EnvironmentSecrets


class Environment(EnvironmentBase):
    id: UUID4
    org_id: UUID4
    created_date: datetime

    class Config:
        orm_mode = True


class EnvironmentClear(Environment):
    class Config:
        orm_mode = True
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class EnvironmentCreate(EnvironmentBase):
    pass


class Environments(BaseSchema):
    count: int
    items: List[Environment]
