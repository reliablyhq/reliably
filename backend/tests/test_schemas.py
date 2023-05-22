import orjson

from reliably_app.schemas import BaseSchema, OkResponse


def test_use_orjson_provider():
    assert BaseSchema.Config.json_loads == orjson.loads


def test_ok_response():
    assert OkResponse().dict() == {"status": "OK"}
