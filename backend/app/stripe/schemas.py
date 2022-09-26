from datetime import datetime
from typing import Any, Dict, List

import ujson
from pydantic import AnyUrl

from app.schemas import BaseSchema

__all__ = [
    "CheckoutSession",
]

class CheckoutSession(BaseSchema):
    link: AnyUrl
    err: str