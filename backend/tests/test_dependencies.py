import pytest
from sqlalchemy import text
from sqlalchemy.exc import InvalidRequestError

from app.dependencies import get_db


@pytest.mark.anyio
async def test_session_closes_transaction_on_closing(stack_ready):
    g = get_db()
    session = await anext(g)
    assert session.in_transaction()

    await g.aclose()
    assert not session.in_transaction()


@pytest.mark.anyio
async def test_session_cannot_be_reused_after_first_commit(stack_ready):
    g = get_db()
    session = await anext(g)
    await session.commit()

    with pytest.raises(InvalidRequestError):
        await session.execute(text("select 1;"))
