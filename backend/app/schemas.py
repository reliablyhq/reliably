from typing import Literal

import ujson
from pydantic import BaseModel

__all__ = ["BaseSchema", "OkResponse"]


class BaseSchema(BaseModel):
    class Config:
        json_loads = ujson.loads
        json_dumps = ujson.dumps


class OkResponse(BaseSchema):
    status: Literal["OK"] = "OK"
