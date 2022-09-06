import ujson

from app.schemas import BaseSchema, OkResponse


def test_use_ujson_provider():
    assert BaseSchema.Config.json_dumps == ujson.dumps
    assert BaseSchema.Config.json_loads == ujson.loads


def test_ok_response():
    assert OkResponse().dict() == {"status": "OK"}
