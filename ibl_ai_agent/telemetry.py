import os

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    ConsoleSpanExporter,
)


def setup_telemetry():
    if os.getenv("IBL_TELEMETRY_ENABLED", "true").lower() != "true":
        return

    provider = TracerProvider()

    output = open(
        os.getenv("IBL_TELEMETRY_FILE", "ibl_traces.jsonl"),
        "a",
        encoding="utf-8",
    )

    exporter = ConsoleSpanExporter(
        out=output,
        formatter=lambda span: span.to_json(indent=None) + "\n",
    )

    provider.add_span_processor(
        SimpleSpanProcessor(exporter)
    )

    trace.set_tracer_provider(provider)