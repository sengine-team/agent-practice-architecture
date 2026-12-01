#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
for skill in decision-records design-a-user-flow design-module-boundaries design-programmatic-interfaces refactor-into-modules scope-budget verify-user-flow work-within-a-module; do
  test -s "$root/skills/$skill/SKILL.md"
done
test -s "$root/skills/decision-records/references/adr-template.md"
# Shared references have one copy, in design-a-user-flow; other skills link to it (docs/adr/0003).
shared="$root/skills/design-a-user-flow/references"
for reference in agent-design-resources drawing-designs implementation-skills keyboard-navigation salt-wireframes ui-patterns worked-example-drawing; do
  test -s "$shared/$reference.md"
done
# Fail if a reference file name appears in more than one skill.
duplicates=$(find "$root/skills" -path '*/references/*' -type f -printf '%f\n' | sort | uniq -d)
if [[ -n $duplicates ]]; then
  printf 'Reference copied into more than one skill:\n%s\n' "$duplicates" >&2
  exit 1
fi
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


def slugs(path):
    headings = re.findall(r"^#+[ \t]+(.+?)[ \t]*$", fence.sub("", path.read_text(encoding="utf-8")), re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}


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
    # A cross-file anchor must name a heading in the target file.
    for target, anchor in re.findall(r"\]\(<?([^)>#\s]+\.md)#([^)>\s]+)", text):
        resolved = (doc.parent / target).resolve()
        if resolved.exists() and anchor not in slugs(resolved):
            broken.append(f"{doc.relative_to(skills)} -> {target}#{anchor}")
if broken:
    print("Broken or out-of-package links:", *broken, sep="\n  ", file=sys.stderr)
    sys.exit(1)
PY
