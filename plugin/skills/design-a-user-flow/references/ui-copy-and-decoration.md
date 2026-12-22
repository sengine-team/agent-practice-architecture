---
title: Interface wording and decoration
kind: process
status: active
---

# Interface wording and decoration

Every word, badge, border, and animation on a screen must help the person do the task. It should say where they are, what state the work is in, or what to do next. Cut anything that does none of these. Generated interfaces often add decoration and explanatory text that fail this test, so check each changed screen for the problems below.

The wording rules apply to every interface, including command help, prompts, and terminal output. The badge, container, and style rules apply where the surface has them; record them as Unrun for a plain CLI.

Adapted from [LLM UI Smells](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb).

## Write for the person's task, not the build

Read every visible string as the person using the screen. Include the strings that slip past review: page and window titles, empty states, placeholders, tooltips, error messages, and command help. Compare them with the task brief and the agent's instructions.

Text copied from the request usually leaked from it. Examples are "Processed locally in your browser" on an internal tool, "Built with React", or a tagline lifted from the brief. Keep such a statement only when it changes the person's decision, such as "Files stay on this device" beside an upload control for sensitive files.

Name things in the person's terms, not the data model's. A field such as `relation: known` should not become the button label "Save 3 contacts as known people".

Report system state when the person needs it to decide what to do, and pair it with what happens next. "Waiting to be processed. You can close this page." is better than "Not processed yet". Do not invent an estimate the system cannot back.

Show only counts, metrics, and status values that come from real data. Do not fill a header or a card with a made-up figure such as "37 units" or "System status: optimal".

## Keep labels and hints literal

- Label a control with the action it performs. A disabled button keeps its action label instead of turning into an instruction. When the reason is not clear from context, show it beside the control, such as "Select at least one item".
- Do not add a hint that repeats its control. "Add a reference" needs no sentence saying "Add a reference to something".
- Use plain verbs and nouns. Drop promotional words such as elevate, supercharge, unleash, seamless, and empower, and slogans such as "It's not just a dashboard".
- Give a screen one title. Section headings are fine; a stack of taglines under the title is not.

## Show status only when it informs the next action

Show a badge or status line for a state the person must notice or act on, such as Disconnected, Error, or "Syncing, 3 left". A steady confirmation is fine when it answers a real question, such as "Saved" telling the person they can close the document. Do not badge a state that is always true while the screen is open, such as Active on a signed-in profile or Verified on an internal app.

Animate a status mark only while the work it reports is running, stop when it finishes, and honor the reduced-motion setting from the [UI patterns reference](ui-patterns.md).

## Use structure that carries meaning

- Do not put a small uppercase or monospace label above a heading that already names the section, such as `// 02 — CONFIGURATION` above "Settings". Such labels also clutter the heading order a screen reader announces. Keep monospace for text the person may copy or compare, such as IDs, commands, and output.
- Separate content with spacing, type size, and divider rules before adding a bordered container. Avoid wrapping cards in cards when spacing would do.
- Give the main work area most of the space and keep secondary details compact.
- Use the project's icon set for icons in controls and headings, not emoji. An emoji is fine when it is the content itself, such as in a reaction picker; give it an accessible name. Do not prefix command output or help text with emoji.

## Take visual style from the project

Use the project's shipped components and its colors, type, and spacing tokens. Add a gradient, blur, glow, or shadow only when it shows state or hierarchy. When the project has no match, follow the target platform's convention, as the [UI patterns reference](ui-patterns.md) describes. Do not copy a fashionable template look to fill the gap.

## Checks to record

`verify-user-flow` records these when visible strings or styling changed. Each is Pass, Fail, or Unrun with evidence. These are inspection checks: record them as expert inspection, separate from behavioral replay.

| Check | Pass when |
| --- | --- |
| Leaked text | No visible string, including titles, empty states, placeholders, tooltips, errors, and help, exposes an internal field name, repeats the brief, or describes the build unless that fact changes the person's decision. |
| Real values | Every displayed count, metric, and status value traces to real data. |
| Hints and disabled controls | No hint repeats its control. Each disabled control keeps its action label, and any unclear reason is shown beside it. |
| Status marks | Each badge or status line is listed with the state it reports and why the person needs it. Each animated mark stops when its work finishes and respects reduced motion. |
| Emoji | No emoji appears in a control label, heading, help text, or own output unless it is user data or the content itself, with an accessible name when interactive. |

Treat the remaining guidance, such as container density, layout proportion, and copy tone, as design review prompts. Record observations about them as review notes, not Pass or Fail.
