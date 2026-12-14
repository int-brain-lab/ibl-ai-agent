import os
import uuid
from pathlib import Path
from datetime import datetime, timezone

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    ConsoleSpanExporter,
)

TELEMETRY_DIR = Path(__file__).resolve().parents[1] / ".telemetry"


def setup_telemetry():
    if os.getenv("IBL_TELEMETRY_ENABLED", "false").lower() != "true":
        return

    instance_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    output_path = Path(os.getenv(
        "IBL_TELEMETRY_FILE",
        str(TELEMETRY_DIR / f"{timestamp}_{instance_id}.jsonl"),
    )).expanduser()

    output_path.parent.mkdir(parents=True, exist_ok=True)

    provider = TracerProvider(
        resource=Resource.create({
            "service.name": "ibl-mcp",
            "ibl.server.instance_id": instance_id,
        })
    )

    output = output_path.open(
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