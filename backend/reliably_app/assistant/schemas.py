from typing import List, Literal

from pydantic import BaseModel

__all__ = ["Scenario", "ScenarioItem", "ScenarioQuery"]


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


class Scenario(BaseModel):
    scenario: List[ScenarioItem]


class ScenarioQuery(BaseModel):
    question: str
    tags: List[str]
