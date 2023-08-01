from datetime import datetime
from pathlib import Path
from typing import Iterator, List

from pydantic import (
    UUID4,
    ConfigDict,
    RootModel,
    SecretStr,
    field_serializer,
    field_validator,
)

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


class EnvironmentVars(RootModel):
    root: List[EnvironmentVar]

    def __iter__(self) -> Iterator[EnvironmentVar]:  # type: ignore
        return iter(self.root)

    def __getitem__(self, item: int) -> EnvironmentVar:
        return self.root[item]


class EnvironmentSecret(BaseSchema):
    model_config = ConfigDict(
        json_encoders={
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }
    )

    key: str
    var_name: str
    value: SecretStr

    @field_serializer("value", when_used="json")
    def dump_value(self, v: SecretStr) -> str | None:
        if not v:
            return None

        return v.get_secret_value()


class EnvironmentSecretAsFile(BaseSchema):
    key: str
    value: SecretStr
    path: str

    @field_serializer("value", when_used="json")
    def dump_value(self, v: SecretStr) -> str | None:
        if not v:
            return None

        return v.get_secret_value()

    @field_validator("path")
    @classmethod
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


class EnvironmentSecrets(RootModel):
    model_config = ConfigDict(
        json_encoders={
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }
    )

    root: List[EnvironmentSecretAsFile | EnvironmentSecret]

    def __iter__(self) -> Iterator[EnvironmentSecretAsFile | EnvironmentSecret]:  # type: ignore  # noqa
        return iter(self.root)

    def __getitem__(
        self, item: int
    ) -> EnvironmentSecretAsFile | EnvironmentSecret:  # noqa
        return self.root[item]


class EnvironmentBase(BaseSchema):
    name: str
    envvars: EnvironmentVars
    secrets: EnvironmentSecrets


class Environment(EnvironmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    org_id: UUID4
    created_date: datetime


class EnvironmentClear(Environment):
    model_config = ConfigDict(
        json_encoders={
            SecretStr: lambda v: v.get_secret_value() if v else None,
        }
    )


class EnvironmentCreate(EnvironmentBase):
    pass


class Environments(BaseSchema):
    count: int
    items: List[Environment]
