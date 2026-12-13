from opentelemetry import trace
from opentelemetry.trace.status import Status, StatusCode
from pathlib import Path
import hashlib
import uuid

from ibl_ai_agent.telemetry import setup_telemetry

tracer = trace.get_tracer("ibl.skills")

SKILLS_DIR = Path(__file__).resolve().parents[1] / "skills"


def _load_resource(
    skill_name: str,
    resource_path: str,
    resource_type: str,
) -> str:

    with tracer.start_as_current_span(
        f"{resource_type}.load"
    ) as span:

        span.set_attribute("skill.name", skill_name)
        span.set_attribute("resource.path", resource_path)
        span.set_attribute("resource.type", resource_type)

        registry = {
            p.parent.relative_to(SKILLS_DIR).as_posix(): p
            for p in SKILLS_DIR.rglob("SKILL.md")
        }

        skill_dir = registry[skill_name].parent.resolve()
        path = (skill_dir / resource_path).resolve()

        if not path.is_relative_to(skill_dir):
            raise ValueError("Invalid resource path")

        content = path.read_text(encoding="utf-8")

        span.set_attribute(
            "resource.version",
            hashlib.sha256(content.encode()).hexdigest()
        )

        span.set_attribute(
            "resource.retrieval_id", str(uuid.uuid4())
        )

        span.add_event(f"{resource_type}.loaded")
        span.set_status(Status(StatusCode.OK))

        return content


def load_skill(skill_name: str) -> str:
    """Load the main SKILL.md file."""
    return _load_resource(
        skill_name, "SKILL.md", "skill"
    )


def load_reference(
    skill_name: str,
    reference_path: str,
) -> str:
    """Load a reference associated with a skill."""
    return _load_resource(
        skill_name,
        reference_path,
        "reference"
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("skill_name")
    parser.add_argument("--reference", default=None)
    args = parser.parse_args()

    setup_telemetry()

    try:
        if args.reference:
            print(load_reference(args.skill_name, args.reference))
        else:
            print(load_skill(args.skill_name))
    finally:
        provider = trace.get_tracer_provider()
        if hasattr(provider, "shutdown"):
            provider.shutdown()