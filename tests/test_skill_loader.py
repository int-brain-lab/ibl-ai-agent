from pathlib import Path

import pytest

from ibl_ai_agent.skill_loader import (
    load_skill,
    load_reference,
    _load_resource,
)

SKILLS_DIR = Path(__file__).resolve().parents[1] / "skills"

@pytest.mark.parametrize(
    "skill_name, resource_path, resource_type, result",
    [
        ("ibl-load", "SKILL.md", "skill", True),
        ("ibl-load", "references/brain_regions_qc.md", "reference", True),
        ("ibl-load", "../SKILL.md", "skill", False),
    ]
)
def test_load_resource_relative_path(skill_name, resource_path, resource_type, result):
    if result:
        content = _load_resource(skill_name, resource_path, resource_type)
        assert isinstance(content, str)
    else:
        with pytest.raises(ValueError):
            _load_resource(skill_name, resource_path, resource_type)

@pytest.mark.parametrize(
    "skill_name",
    [
        "ibl-load",
        "ibl-analyze",
        "ibl-anatomy",
    ]
)
def test_load_skill(skill_name):
    expected = (SKILLS_DIR / skill_name / "SKILL.md").read_text(
        encoding="utf-8"
    )

    assert load_skill(skill_name) == expected

@pytest.mark.parametrize(
    "skill_name, reference_path",
    [
        ("ibl-load", "references/brain_regions_qc.md"),
        ("ibl-analyze", "references/brainbox_routing.md"),
        ("ibl-anatomy", "references/atlas_navigation.md"),
    ]
)
def test_load_reference(skill_name, reference_path):
    expected = (SKILLS_DIR / skill_name / reference_path).read_text(
        encoding="utf-8"
    )

    assert load_reference(skill_name, reference_path) == expected 

@pytest.mark.parametrize(
    "reference_path",
    [
        "../SKILL.md",
        "../ibl-analyze/SKILL.md",
    ]
)
def test_load_reference_rejects_path_traversal(reference_path):
    with pytest.raises(ValueError):
        load_reference("ibl-load", reference_path)

def test_reject_unknown_skill():
    with pytest.raises(KeyError):
        load_skill("nonexistent-skill")
    with pytest.raises(KeyError):
        load_reference("nonexistent-skill", "references/brain_regions_qc.md")

def test_load_missing_reference():
    with pytest.raises(FileNotFoundError):
        load_reference("ibl-load", "references/nonexistent.md")