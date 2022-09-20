from datetime import datetime
from typing import Any, Dict, List

import ujson
from pydantic import UUID4, Json, validator

from app.schemas import BaseSchema

__all__ = [
    "Experiment",
    "ExperimentCreate",
    "Experiments",
    "ExperimentImport",
    "ExperimentsBasic",
    "ExperimentsSummary",
]


class ExperimentBase(BaseSchema):  # pragma: no cover
    definition: Json[Dict[str, Any]]  # type: ignore

    @validator("definition", pre=True)
    def ensure_json_string(cls, v, **kwargs) -> Json:  # type: ignore
        if isinstance(v, dict):
            v = ujson.dumps(v)
        return v


class Experiment(ExperimentBase):
    id: UUID4
    org_id: UUID4
    created_date: datetime

    class Config:
        orm_mode = True


class ExperimentBasic(BaseSchema):
    id: str
    title: str


class ExperimentSummary(BaseSchema):
    id: str
    title: str
    created_by: str | None
    created_date: datetime
    org_id: UUID4
    last_statuses: List[str]
    last_execution: datetime | None


class ExperimentCreate(ExperimentBase):
    pass


class Experiments(BaseSchema):
    count: int
    items: List[Experiment]


class ExperimentsBasic(BaseSchema):
    count: int
    items: List[ExperimentBasic]


class ExperimentsSummary(BaseSchema):
    count: int
    items: List[ExperimentSummary]


class ExperimentImport(BaseSchema):
    experiment: Json[Dict[str, Any]]  # type: ignore

    @validator("experiment")
    def valid_chaostoolkit_experiment(cls, v, **kwargs) -> Json:  # type: ignore
        extensions = v.get("extensions", [])
        for extension in extensions:
            if extension.get("name") == "reliably":
                extensions.remove(extension)
                break

        configuration = v.get("configuration", {})
        for k in list(configuration.keys()):
            if k.startswith("reliably"):
                configuration.pop(k, None)

        controls = v.get("controls", [])
        for c in controls:
            if c["name"] == "reliably":
                controls.remove(c)
                break

        return v


{
    "count": 1,
    "items": [
        {
            "created_date": "...",
            "id": "...",
            "org_id": "...",
            "definition": {"title": "...", "method": []},
        }
    ],
}
