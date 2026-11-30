# A short architecture decision record

Use the repository’s own format first. Otherwise place a short Markdown file under `docs/adr/` with a title someone could search for. Use the actual decision date and status. If a required date is unknown, ask for it and leave the record in draft until it can be filed accurately. A proposed record describes the recommendation and the question still open.

```markdown
---
status: accepted
date: YYYY-MM-DD
---
# <State the choice>

<What constraint forced a choice? What did we choose, and why?>
<Which consequence should a maintainer understand before changing it?>
```

## Example

**Keep the pytest reminder in the optional build plugin**

Contributors can run the repo’s tests with just and the Python toolchain. Putting the reminder in repo-local agent settings would also show it to contributors whose agents trust the checkout, even if they never installed our plugin. We chose to put the reminder in the plugin and keep scratch handling in the test recipe. The cost is that we maintain and test hook delivery separately for each supported agent.

The commands for installing the plugin belong in its README. A later rename of the recipe can usually be explained in the commit.

## Repositories using Agent Practice Sprawl ADR lint

Use `docs/adr/NNNN-kebab-title.md` with a unique four-digit number, a valid calendar date, and one of `proposed`, `accepted`, `superseded`, or `rejected`. When replacing an earlier record, keep its original body, mark it `superseded`, and set `superseded_by: 0013` to the actual successor’s number. Check for numbering collisions when branches meet and update references after renumbering.

If the project has explicitly decided to guard a retired implementation, give its rejected record the retired path globs and configure their matching Agent Practice Sprawl entry before removing the old module. For example, a rejected record at `docs/adr/0012-retire-exporter-loader.md` could declare:

```yaml
status: rejected
date: 2026-11-23
paths:
  - "src/gallery/plugins/**"
```

```toml
[[rejected]]
name = "exporter-loader"
paths = ["src/gallery/plugins/**"]
decision = "docs/adr/0012-retire-exporter-loader.md: the two built-in exporters cover the supported formats"
```

Ordinary alternatives discussed in an accepted record need no path guard. Run `agent-practice-sprawl adr-lint` when the repo uses this check.
