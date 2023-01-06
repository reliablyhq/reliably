from datetime import datetime
from typing import List

from pydantic import UUID4, SecretStr

from app.schemas import BaseSchema

__all__ = [
    "EnvironmentSecret",
    "EnvironmentSecrets",
    "Environment",
    "EnvironmentCreate",
    "Environments",
]


class EnvironmentVar(BaseSchema):
    env_name: str
    value: str


class EnvironmentVars(BaseSchema):
    __root__: List[EnvironmentVar]


class EnvironmentSecret(BaseSchema):
    key: str
    env_name: str
    value: SecretStr

    class Config:
        json_encoders = {
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }


class EnvironmentSecrets(BaseSchema):
    __root__: List[EnvironmentSecret]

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


class EnvironmentCreate(EnvironmentBase):
    pass


class Environments(BaseSchema):
    count: int
    items: List[Environment]
