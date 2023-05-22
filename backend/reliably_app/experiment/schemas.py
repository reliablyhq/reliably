from datetime import datetime
from typing import Any, Dict, List

import orjson
from pydantic import UUID4, Json, validator

from reliably_app.schemas import BaseSchema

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
            v = orjson.dumps(v)
        return v


class Experiment(ExperimentBase):
    id: UUID4
    org_id: UUID4
    template_id: UUID4 | None
    created_date: datetime
    executions_count: int | None

    class Config:
        orm_mode = True


class ExperimentBasic(BaseSchema):
    id: str
    template_id: UUID4 | None
    title: str
    executions_count: int | None


class ExperimentSummary(BaseSchema):
    id: str
    title: str
    created_by: str | None
    created_date: datetime
    org_id: UUID4
    template_id: UUID4 | None
    last_statuses: List[str | None]
    last_execution: datetime | None
    score: float | None
    trend: List[tuple[UUID4, str, float]] | None
    executions_count: int | None


class ExperimentCreate(ExperimentBase):
    template_id: UUID4 | None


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

        controls = v.get("controls", [])
        for c in controls:
            if c["name"] == "reliably":
                controls.remove(c)
                break

        return v
