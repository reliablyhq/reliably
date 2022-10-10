from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import UUID4, Field, validator

from app.schemas import BaseSchema

__all__ = [
    "CatalogItemMetadata",
    "CatalogItemSpec",
    "CatalogItemManifest",
    "Catalog",
    "CatalogCreate",
]


class CatalogItemMetadata(BaseSchema):
    name: str
    labels: Dict[str, str]
    annotations: Dict[str, str] | None

    @validator("labels")
    def ensure_required_keys(  # type: ignore
        cls, v, **kwargs
    ) -> Dict[str, str]:
        target = v.get("reliably.com/target")
        if target is None or target.strip() == "":
            raise ValueError("missing 'reliably.com/target' label")

        svc = v.get("reliably.com/service")
        if svc is None or svc.strip() == "":
            raise ValueError("missing 'reliably.com/service' label")

        return v


class CatalogItemSpecSchemaArgument(BaseSchema):
    name: str
    title: str
    default: Any | None
    type: str = "string"
    required: bool = False


class CatalogItemSpecSchema(BaseSchema):
    arguments: List[List[CatalogItemSpecSchemaArgument]]


class CatalogItemSpec(BaseSchema):
    provider: Literal["chaostoolkit"] = "chaostoolkit"
    type: Literal["experiment", "control", "action", "probe"]
    item_schema: CatalogItemSpecSchema = Field(alias="schema")
    template: Dict[str, Any]


class CatalogItemManifest(BaseSchema):
    metadata: CatalogItemMetadata
    spec: CatalogItemSpec


class CatalogCreate(CatalogItemManifest):
    pass


class CatalogItem(BaseSchema):
    id: UUID4
    org_id: UUID4
    user_id: UUID4 | None
    created_date: datetime
    manifest: CatalogItemManifest

    class Config:
        orm_mode = True


class Catalog(BaseSchema):
    count: int
    items: List[CatalogItem]
