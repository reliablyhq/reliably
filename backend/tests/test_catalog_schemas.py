import pytest
from pydantic import ValidationError

from app.catalog.schemas import CatalogItemMetadata


def test_requires_labels():
    with pytest.raises(ValidationError) as x:
        CatalogItemMetadata.parse_obj({"name": "hello"})

    r = x.value.errors()[0]
    assert r["loc"] == ("labels",)
    assert r["msg"] == "field required"
    assert r["type"] == "value_error.missing"


def test_requires_target_label():
    with pytest.raises(ValidationError) as x:
        CatalogItemMetadata.parse_obj({"name": "hello", "labels": {"y": "9"}})

    r = x.value.errors()[0]
    assert r["loc"] == ("labels",)
    assert r["msg"] == "missing 'reliably.com/target' label"
    assert r["type"] == "value_error"


def test_requires_svc_label():
    with pytest.raises(ValidationError) as x:
        CatalogItemMetadata.parse_obj(
            {"name": "hello", "labels": {"reliably.com/target": "gcp"}}
        )

    r = x.value.errors()[0]
    assert r["loc"] == ("labels",)
    assert r["msg"] == "missing 'reliably.com/service' label"
    assert r["type"] == "value_error"
