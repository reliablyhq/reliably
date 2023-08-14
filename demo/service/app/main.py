import asyncio
import signal
from contextlib import contextmanager
from datetime import datetime
from types import FrameType
from typing import Iterator, List

import orjson
from fastapi import FastAPI, HTTPException, status, WebSocket
import requests
from opentelemetry import trace
from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
from opentelemetry.instrumentation.fastapi import (  # type: ignore
    FastAPIInstrumentor,
)
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.propagate import set_global_textmap
from opentelemetry.sdk.resources import Resource, get_aggregated_resources
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace.span import Span
from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
from opentelemetry.propagators.cloud_trace_propagator import (
    CloudTraceFormatPropagator,
)
from opentelemetry.resourcedetector.gcp_resource_detector import (
    GoogleCloudResourceDetector, NoGoogleResourcesFound
)
from pydantic import BaseModel, UUID4
from pydantic_settings import BaseSettings
from sqlalchemy import func, Column, select, text
from sqlalchemy.ext.asyncio import (
    AsyncSession, async_sessionmaker, create_async_engine
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.dialects.postgresql.asyncpg import (
    AsyncAdapt_asyncpg_connection,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.util import await_only
from google.cloud.sql.connector import Connector, IPTypes

app = FastAPI()


class Settings(BaseSettings):
    db_connection_name: str
    db_user: str
    db_password: str
    db_name: str
    db_public: bool = False
    db_host: str | None = None

    class Config:
        env_prefix = "reliably_demo_"
        env_nested_delimiter = "_"
        env_file_encoding = "utf-8"


settings = Settings()


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()")
    )
    created_date: Mapped[datetime] = mapped_column(server_default=func.now())
    name: Mapped[str] = mapped_column(unique=True, index=True)
    data = Column(JSONB)


def _json_dumps(*args, **kwargs) -> str:  # type: ignore[no-untyped-def]
    return orjson.dumps(*args, **kwargs).decode("utf-8")


class BaseSchema(BaseModel):
    class Config:
        json_loads = orjson.loads
        json_dumps = _json_dumps
        orm_mode = True


class UserSchema(BaseSchema):
    id: UUID4
    name: str
    created_date: datetime
    data: dict


class NewUserSchema(BaseSchema):
    name: str
    data: dict


class UsersSchema(BaseSchema):
    __root__: List[UserSchema]


async def get_conn():
    loop = asyncio.get_running_loop()
    async with Connector(loop=loop) as connector:
        conn = await connector.connect_async(
            settings.db_connection_name,
            "asyncpg",
            user=settings.db_user,
            password=settings.db_password,
            db=settings.db_name,
            ip_type= IPTypes.PUBLIC if settings.db_public else IPTypes.PRIVATE
        )
        return conn


def adapted_creator():
    dbapi = engine.dialect.dbapi
    return AsyncAdapt_asyncpg_connection(
        dbapi,
        await_only(get_conn()),
        prepared_statement_cache_size=100,
    )


engine = create_async_engine("postgresql+asyncpg://", creator=adapted_creator)
async_session = async_sessionmaker(engine, expire_on_commit=False)
ws_lock = asyncio.Lock()
ws_queues = []
background_tasks = set()
finished_event = asyncio.Event()
users_queue = asyncio.Queue()
ws_lock = asyncio.Lock()
connections = []



async def broadcast(message: str) -> None:
    async with ws_lock:
        for connection in connections:
            await connection.send_text(message)


async def add_connection(connection: WebSocket) -> None:
    async with ws_lock:
        connections.append(connection)


async def remove_connection(connection: WebSocket) -> None:
    async with ws_lock:
        connections.remove(connection)


def instrument_app(app: FastAPI) -> None:
    try:
        resources = get_aggregated_resources(
            [GoogleCloudResourceDetector(raise_on_error=True)],
            initial_resource=Resource.create({"service.name": "demo"})
        )
    except NoGoogleResourcesFound:
        resources = Resource.create({"service.name": "demo"})
    provider = TracerProvider(resource=resources)
    exporter = CloudTraceSpanExporter()
    # wait until release 0.37
    set_global_textmap(CloudTraceFormatPropagator())

    processor = BatchSpanProcessor(exporter)
    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
    trace.get_tracer(__name__)

    AsyncPGInstrumentor().instrument()
    FastAPIInstrumentor.instrument_app(app)
    SQLAlchemyInstrumentor().instrument(
        engine=engine.sync_engine,  # type: ignore
        enable_commenter=True,
        commenter_options={},
    )
    HTTPXClientInstrumentor().instrument()


@contextmanager
def span(name: str, attributes: dict[str, str] | None = None) -> Iterator[Span]:
    tracer = trace.get_tracer(__name__)
    with tracer.start_as_current_span(name, attributes=attributes) as span:
        yield span


async def fanout(to_dispatch: asyncio.Queue) -> None:
    while not finished_event.is_set():
        data = await to_dispatch.get()
        async with ws_lock:
            for q in ws_queues:
                await q.put(data)
        if data is None:
            break


@app.on_event("startup")
async def startup_event() -> None:
    default_sigint_handler = signal.getsignal(signal.SIGINT)
    def terminate_now(signum: int, frame: FrameType = None):
        finished_event.set()
        default_sigint_handler(signum, frame)
    signal.signal(signal.SIGINT, terminate_now)


    instrument_app(app)

    with span("start-app"):
        async with engine.connect() as conn:
            task = asyncio.create_task(fanout(users_queue))
            background_tasks.add(task)

            await conn.run_sync(Base.metadata.create_all)
            await conn.commit()


@app.on_event("shutdown")
async def shutdown_event() -> None:
    await users_queue.put(None)

    with span("shutdown-app"):
        #async with engine.connect() as conn:
        #    await conn.run_sync(Base.metadata.drop_all)
        #    await conn.commit()
        await engine.dispose()


@app.get("/users")
async def get_users() -> UsersSchema:
    with span("get-users"):
        async with AsyncSession(engine) as session:
            result = await session.execute(select(User))
            users = result.scalars().all()
            return UsersSchema.from_orm(users)


@app.get("/users/{user_id}")
async def get_user(user_id: UUID4) -> UserSchema:
    with span("get-user"):
        async with AsyncSession(engine) as session:
            result = await session.execute(select(User).where(User.id==user_id))
            user = result.scalars().first()
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
            return UserSchema.from_orm(user)


@app.post("/users/new")
async def add_user(new_user: NewUserSchema) -> UserSchema:
    with span("new-user"):
        async with AsyncSession(engine) as session:
            user = User(name=new_user.name, data=new_user.data)
            session.add(user)

            try:
                await session.commit()
            except IntegrityError:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT)
            
            await session.refresh(user)
            u = UserSchema.from_orm(user)
            await broadcast(u.json())
            return u


@app.websocket("/ws")
async def users_stream(websocket: WebSocket):
    await websocket.accept()
    await add_connection(websocket)
    try:
        while True:
            await websocket.receive_text()
            
            if finished_event.is_set():
                await websocket.close()
                break
    finally:
        await remove_connection(websocket)
