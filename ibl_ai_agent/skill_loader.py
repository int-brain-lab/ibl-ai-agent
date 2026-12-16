from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parents[1] / "skills"


def _load_resource(
    skill_name: str,
    resource_path: str,
) -> str:
    """Load a resource associated with a skill."""
    registry = {
        p.parent.relative_to(SKILLS_DIR).as_posix(): p
        for p in SKILLS_DIR.rglob("SKILL.md")
    }

    skill_dir = registry[skill_name].parent.resolve()
    path = (skill_dir / resource_path).resolve()

    if not path.is_relative_to(skill_dir):
        raise ValueError("Invalid resource path")

    content = path.read_text(encoding="utf-8")

    return content


def load_skill(skill_name: str) -> str:
    """Load the main SKILL.md file."""
    return _load_resource(
        skill_name, "SKILL.md"
    )


def load_reference(
    skill_name: str,
    reference_path: str,
) -> str:
    """Load a reference associated with a skill."""
    return _load_resource(
        skill_name,
        reference_path,
    )