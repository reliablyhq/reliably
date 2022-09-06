from app.dependencies import get_db


def test_get_db_session():
    session = next(get_db())
    assert session is not None
