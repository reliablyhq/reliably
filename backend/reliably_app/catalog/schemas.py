from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import UUID4, Field

from reliably_app.schemas import BaseSchema

__all__ = [
    "CatalogItemMetadata",
    "CatalogItemSpec",
    "CatalogItemManifest",
    "Catalog",
    "CatalogItemCreate",
]


class CatalogItemMetadata(BaseSchema):
    name: str
    labels: List[str]
    annotations: Dict[str, str] | None


class CatalogItemSpecBaseSchema(BaseSchema):
    title: str
    help: str
    placeholder: str
    default: Any | None
    type: Literal["string", "number", "integer", "float", "boolean", "object"]
    required: bool = False


class CatalogItemSpecSchemaArgument(CatalogItemSpecBaseSchema):
    name: str


class CatalogItemSpecSchemaConfiguration(CatalogItemSpecBaseSchema):
    key: str


class CatalogItemSpecSchema(BaseSchema):
    arguments: List[CatalogItemSpecSchemaArgument] | None
    configuration: List[CatalogItemSpecSchemaConfiguration] | None


class CatalogItemSpec(BaseSchema):
    provider: Literal["chaostoolkit"] = "chaostoolkit"
    type: Literal["experiment", "control", "action", "probe"]
    item_schema: CatalogItemSpecSchema = Field(alias="schema")
    template: Dict[str, Any]


class CatalogItemManifest(BaseSchema):
    metadata: CatalogItemMetadata
    spec: CatalogItemSpec


class CatalogItemCreate(CatalogItemManifest):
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
