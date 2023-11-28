from datetime import datetime
from typing import List, Literal

from pydantic import UUID4, BaseModel

__all__ = ["Scenario", "ScenarioItem", "ScenarioQuery", "ScenarioSuggestion"]


class ScenarioItemParameter(BaseModel):
    key: str
    title: str
    type: str
    required: bool


class ScenarioItem(BaseModel):
    name: str
    type: Literal["action", "probe"]
    tags: List[str]
    purpose: str
    parameters: List[ScenarioItemParameter]


class ScenarioSuggestion(BaseModel):
    items: List[ScenarioItem]


class ScenarioQuery(BaseModel):
    question: str
    tags: List[str]


class ScenarioMeta(BaseModel):
    pass


class Scenario(BaseModel):
    id: UUID4
    org_id: UUID4
    user_id: UUID4
    experiment_id: UUID4 | None = None
    created_date: datetime
    query: ScenarioQuery
    suggestion: ScenarioSuggestion
    meta: ScenarioMeta
