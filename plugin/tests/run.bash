#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
for skill in decision-records design-a-user-flow design-data-evolution design-domain-states-and-boundaries design-module-boundaries design-programmatic-interfaces design-test-boundaries refactor-into-modules scope-budget verify-user-flow work-within-a-module; do
	test -s "$root/skills/$skill/SKILL.md"
done
test -s "$root/skills/decision-records/references/adr-template.md"
shared="$root/skills/design-a-user-flow/references"
for reference in agent-design-resources drawing-designs implementation-skills keyboard-navigation ui-copy-and-decoration ui-patterns worked-example-drawing; do
	test -s "$shared/$reference.md"
done
duplicates=$(find "$root/skills" -path '*/references/*' -type f -printf '%f\n' | sort | uniq -d)
[[ -z $duplicates ]] || {
	printf 'Reference copied into more than one skill:\n%s\n' "$duplicates" >&2
	exit 1
}
python3 - "$root/skills" <<'PY'
import pathlib, re, sys
skills = pathlib.Path(sys.argv[1]); broken = []
required = {
    "design-domain-states-and-boundaries": ("state machine", "parse, don't validate", "partial failure", "idempoten", "event × channel", "single-writer", "silent dead-end", "explicit lifelines"),
    "design-data-evolution": ("schema invariant", "expand-and-contract", "golden", "backward-compatible"),
    "design-test-boundaries": ("zero-mock", "port contract", "parity", "internal mock"),
    "design-module-boundaries": ("functional core", "imperative shell", "composition root", "parnas", "ousterhout", "deletion test", "capabilities=[]"),
}
fence = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.M | re.S)
def slugs(path):
    headings = re.findall(r"^#+[ \t]+(.+?)[ \t]*$", fence.sub("", path.read_text(encoding="utf-8")), re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}
for name, phrases in required.items():
    text = (skills / name / "SKILL.md").read_text(encoding="utf-8").lower(); missing = [phrase for phrase in phrases if phrase not in text]
    broken.extend([f"{name} missing {missing}"] if missing else [])
for doc in sorted(skills.rglob("*.md")):
    text = fence.sub("", doc.read_text(encoding="utf-8"))
    for target in re.findall(r"\]\(<?([^)>#\s]+)", text):
        if "://" in target:
            continue
        resolved = (doc.parent / target).resolve()
        if not resolved.exists() or not resolved.is_relative_to(skills.resolve()):
            broken.append(f"{doc.relative_to(skills)} -> {target}")
    for target, anchor in re.findall(r"\]\(<?([^)>#\s]+\.md)#([^)>\s]+)", text):
        resolved = (doc.parent / target).resolve()
        if resolved.exists() and anchor not in slugs(resolved):
            broken.append(f"{doc.relative_to(skills)} -> {target}#{anchor}")
if broken:
    print("Broken or out-of-package links:", *broken, sep="\n  ", file=sys.stderr); sys.exit(1)
PY
