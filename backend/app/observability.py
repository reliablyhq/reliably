from fastapi import FastAPI
from opentelemetry import trace  # type: ignore
from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
from opentelemetry.instrumentation.fastapi import (  # type: ignore
    FastAPIInstrumentor,
)
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.instrumentation.psycopg2 import Psycopg2Instrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from .config import Settings

__all__ = ["setup_exporter", "instrument_app"]


def instrument_app(app: FastAPI) -> None:  # pragma: no cover
    """
    Configure various OLTP instrumentations to record traces, metrics and
    events of our application.
    """
    tracer = trace.get_tracer(__name__)
    LoggingInstrumentor().instrument(
        tracer_provider=tracer, set_logging_format=False
    )
    FastAPIInstrumentor.instrument_app(app, tracer_provider=tracer)
    AsyncPGInstrumentor().instrument()
    Psycopg2Instrumentor().instrument(
        enable_commenter=True, commenter_options={}
    )
    SQLAlchemyInstrumentor().instrument(
        engine=app.db_engine.sync_engine,  # type: ignore
        enable_commenter=True,
        commenter_options={},
    )
    HTTPXClientInstrumentor().instrument(tracer_provider=tracer)


def setup_exporter(settings: Settings) -> None:  # pragma: no cover
    collector_endpoint = settings.OTEL_EXPORTER_OTLP_ENDPOINT
    if not collector_endpoint:
        return

    headers = {}
    if settings.OTEL_EXPORTER_OTLP_HEADERS:
        for s in settings.OTEL_EXPORTER_OTLP_HEADERS.split(","):
            k, v = s.split("=", 1)
            headers[k] = v

    resource = Resource(attributes={"service.name": settings.OTEL_SERVICE_NAME})

    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=collector_endpoint, headers=headers)
    processor = BatchSpanProcessor(exporter)
    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
    trace.get_tracer(__name__)
