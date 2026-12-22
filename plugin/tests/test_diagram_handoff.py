from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def test_diagram_handoff() -> None:
    reference = SKILLS / "design-a-user-flow" / "references" / "drawing-designs.md"
    text = reference.read_text(encoding="utf-8")
    for route in ("explain-with-plantuml", "illustrate-doc", "scan-diagrams"):
        assert f"agent-practice-diagramming:{route}" in text, reference


def test_no_skill_teaches_a_drawing_tool() -> None:
    # Diagramming chooses the tool and renders (docs/adr/0002).
    for doc in SKILLS.rglob("*.md"):
        text = doc.read_text(encoding="utf-8")
        for tool in ("plantuml -", "@start", "rsvg-convert", "Salt", "Mermaid", "Excalidraw", "viewBox"):
            assert tool not in text, f"{doc} names drawing tool {tool!r}"


def test_drawing_skills_link_the_one_drawing_reference() -> None:
    for name in ("design-domain-states-and-boundaries", "design-module-boundaries", "design-programmatic-interfaces"):
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        assert "](../design-a-user-flow/references/drawing-designs.md)" in text, name


def test_architecture_ships_eleven_skills() -> None:
    assert {path.parent.name for path in SKILLS.glob("*/SKILL.md")} == {
        "decision-records", "design-a-user-flow", "design-data-evolution",
        "design-domain-states-and-boundaries", "design-module-boundaries",
        "design-programmatic-interfaces", "design-test-boundaries",
        "refactor-into-modules", "scope-budget", "verify-user-flow",
        "work-within-a-module",
    }
