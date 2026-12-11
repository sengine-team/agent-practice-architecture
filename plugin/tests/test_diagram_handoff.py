from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
DRAWING = "](../design-a-user-flow/references/drawing-designs.md)"
TOOLS = ("plantuml -", "@start", "rsvg-convert", "Salt", "Mermaid", "Excalidraw", "viewBox")
ROUTES = ("explain-with-plantuml", "illustrate-doc", "scan-diagrams")
SKILL_NAMES = {
    "decision-records", "design-a-user-flow", "design-module-boundaries",
    "design-programmatic-interfaces", "refactor-into-modules", "scope-budget",
    "verify-user-flow", "work-within-a-module",
}


def test_diagram_handoff() -> None:
    reference = SKILLS / "design-a-user-flow/references/drawing-designs.md"
    text = reference.read_text(encoding="utf-8")
    for route in ROUTES:
        assert f"agent-practice-diagramming:{route}" in text, reference


def test_no_skill_teaches_a_drawing_tool() -> None:
    for doc in SKILLS.rglob("*.md"):
        text = doc.read_text(encoding="utf-8")
        for tool in TOOLS:
            assert tool not in text, f"{doc} names drawing tool {tool!r}"


def test_drawing_skills_link_the_one_drawing_reference() -> None:
    for name in ("design-module-boundaries", "design-programmatic-interfaces"):
        assert DRAWING in (SKILLS / name / "SKILL.md").read_text(encoding="utf-8"), name


def test_architecture_ships_eight_skills() -> None:
    assert {path.parent.name for path in SKILLS.glob("*/SKILL.md")} == SKILL_NAMES
