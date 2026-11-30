#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
for skill in decision-records design-a-user-flow design-module-boundaries design-programmatic-interfaces refactor-into-modules scope-budget verify-user-flow work-within-a-module; do
  test -s "$root/skills/$skill/SKILL.md"
done
test -s "$root/skills/decision-records/references/adr-template.md"
for skill in design-a-user-flow design-module-boundaries design-programmatic-interfaces refactor-into-modules verify-user-flow work-within-a-module; do
  test -s "$root/skills/$skill/references/implementation-skills.md"
done
for skill in design-a-user-flow design-module-boundaries design-programmatic-interfaces verify-user-flow; do
  test -s "$root/skills/$skill/references/worked-example-drawing.md"
done
for skill in design-a-user-flow verify-user-flow; do
  for reference in agent-design-resources keyboard-navigation ui-patterns; do
    test -s "$root/skills/$skill/references/$reference.md"
  done
done
for skill in design-a-user-flow design-module-boundaries design-programmatic-interfaces; do
  test -s "$root/skills/$skill/references/drawing-designs.md"
  test -s "$root/skills/$skill/references/salt-wireframes.md"
done
examples="$root/skills/design-a-user-flow/examples/salt-patterns"
test -s "$examples/README.md"
for name in navigation forms states composed-controls transient-panels batch-and-grid choose-and-reorder intake-and-review folder-and-access treegrid-selection resume-and-conflict; do
  test -s "$examples/$name.puml"
  test -s "$examples/$name.svg"
done

# Every relative Markdown link in a shipped skill must resolve inside the packaged skills.
python3 - "$root/skills" <<'PY'
import pathlib
import re
import sys

skills = pathlib.Path(sys.argv[1])
broken = []
# Links inside fenced code blocks are examples of text to write, not links to follow.
fence = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.M | re.S)
for doc in sorted(skills.rglob("*.md")):
    text = fence.sub("", doc.read_text(encoding="utf-8"))
    for target in re.findall(r"\]\(<?([^)>#\s]+)", text):
        if "://" in target:
            continue
        resolved = (doc.parent / target).resolve()
        if not resolved.exists() or not resolved.is_relative_to(skills.resolve()):
            broken.append(f"{doc.relative_to(skills)} -> {target}")
if broken:
    print("Broken or out-of-package links:", *broken, sep="\n  ", file=sys.stderr)
    sys.exit(1)
PY
