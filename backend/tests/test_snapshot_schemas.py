import pytest
from pydantic import ValidationError

from reliably_app.snapshot.schemas import SnapshotServiceItem


def test_item_as_string():
    assert (
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "string", "value": "hello"}
        ).value
        == "hello"
    )

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "string", "value": 98}
        )


def test_item_as_int():
    assert (
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "int", "value": 90}
        ).value
        == 90
    )

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "int", "value": "boom"}
        )

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "int", "value": 90.9}
        )


def test_item_as_float():
    assert (
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "float", "value": 90.0}
        ).value
        == 90.0
    )

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "float", "value": "boom"}
        )

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "float", "value": 90}
        )


def test_item_as_mapping():
    assert SnapshotServiceItem.parse_obj(
        {"name": "stuff", "type": "mapping", "value": {"key": "value"}}
    ).value == {"key": "value"}

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "mapping", "value": "boom"}
        )


def test_item_as_list():
    assert SnapshotServiceItem.parse_obj(
        {"name": "stuff", "type": "list", "value": [1, 2, 3]}
    ).value == [1, 2, 3]

    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "list", "value": "boom"}
        )


def test_unknown_value_type():
    with pytest.raises(ValidationError):
        SnapshotServiceItem.parse_obj(
            {"name": "stuff", "type": "zorg", "value": "boom"}
        )
