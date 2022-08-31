from uuid import uuid4

from app.account import models


def test_user_has_and_id():
    user_id = uuid4()
    u = models.User(id=user_id)
    assert u.id == user_id
