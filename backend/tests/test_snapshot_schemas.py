import pytest
from pydantic import ValidationError

from reliably_app.snapshot.schemas import SnapshotResourceItem


def test_item_as_string():
    assert (
        SnapshotResourceItem.model_validate(
            {"type": "string", "value": "hello"}
        ).value
        == "hello"
    )

    with pytest.raises(ValueError):
        SnapshotResourceItem.model_validate(
            {"type": "string", "value": 98}
        )


def test_item_as_int():
    assert (
        SnapshotResourceItem.model_validate(
            {"type": "integer", "value": 90}
        ).value
        == 90
    )

    with pytest.raises(ValueError):
        SnapshotResourceItem.model_validate(
            {"type": "integer", "value": "boom"}
        )

    with pytest.raises(ValueError):
        SnapshotResourceItem.model_validate(
            {"type": "integer", "value": 90.9}
        )


def test_item_as_float():
    assert (
        SnapshotResourceItem.model_validate(
            {"type": "float", "value": 90.0}
        ).value
        == 90.0
    )

    with pytest.raises(ValueError):
        SnapshotResourceItem.model_validate(
            {"type": "float", "value": "boom"}
        )

    with pytest.raises(ValueError):
        SnapshotResourceItem.model_validate(
            {"type": "float", "value": 90}
        )


def test_item_as_object():
    assert SnapshotResourceItem.model_validate(
        {"type": "mapping", "value": {"key": "value"}}
    ).value == {"key": "value"}

    with pytest.raises(ValueError):
        SnapshotResourceItem.model_validate(
            {"type": "mapping", "value": "boom"}
        )


def test_unknown_value_type():
    with pytest.raises(ValidationError):
        SnapshotResourceItem.model_validate(
            {"type": "zorg", "value": "boom"}
        )
