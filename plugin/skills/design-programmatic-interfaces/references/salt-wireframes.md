---
kind: process
status: active
---

# Compose and review PlantUML Salt wireframes

Use Salt for a static sketch of standard controls, pane relationships, and alternate screen states. It is a good fit for source-controlled Markdown, where a small text edit should update both a pane sketch and the larger page. Use plain SVG when exact geometry or overlays drive the decision, and a local HTML/CSS prototype when the review needs natural reflow, scroll, or interaction. Use a PlantUML activity or sequence diagram for behavior across steps. [PlantUML Salt](https://plantuml.com/salt) · [PlantUML preprocessing](https://plantuml.com/preprocessing) · [SVG reference](https://developer.mozilla.org/en-US/docs/Web/SVG) · [CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)

## Select the level of detail

| Review question | Draw | Put it in the document |
| --- | --- | --- |
| How does this one control or pane work? | A focused pane sketch in its relevant state. | Embed it beside the section that describes that pane. Caption what to review and link the source. |
| Do the shell and panes fit together? | A screen that places the same pane sources under shared navigation, status, and actions. | Embed the full screen for orientation and link to pane details. Show a separate compact arrangement when content moves. |
| What changes across a task? | An activity or sequence diagram with links to the relevant screen states. | Place the flow first. Put the screen references beside the corresponding steps or in a short state table. |

## Build from small Salt grids

- A line is a row and `|` separates cells. Nest a grid in a cell to compose a toolbar, work area, inspector, or footer. Use `{+` for an outline and `{#` for a table grid. Use a titled group when a pane needs its own label.
- Use a blank cell `.` between adjacent panes to make a gutter. Use a row containing `.` between bands, or inside a pane to give a preview or content region more height. Use `*` to extend the previous cell across a column. Use `[Action]` for a button, quoted text for a field, `^Choice^` for a menu, and a tree or table for structured data.
- Salt sizes regions from their contents. Use realistic sample copy and visible empty space to show relative size. A quoted field with spaces increases the field width and still looks like a field. Choose SVG for a specified pixel width or fixed aspect ratio. Choose HTML/CSS for a fractional grid or actual breakpoints.
- Distinguish focus, selection, and disabled controls with labels or visibly different treatments. Show the important state rather than every possible row or action.

## Sketch controls that Salt cannot draw

Inventory the controls before drawing. For a control without a Salt primitive, compose a labeled stand-in and record the behavior the sketch leaves open. Choose SVG or a local prototype when that missing behavior determines the design.

## Reuse sources across pane and screen renders

Put a reused pane in a local `.iuml` procedure. Keep a small `.puml` wrapper for a standalone pane render and use the same include in the full screen. Compose source grids and render the whole screen once. This keeps the layout readable in diffs and the labels consistent across views. Prefer a single self-contained `.puml` when the pane is used once.

A procedure can take an optional suffix, for example to open the cell where a second pane begins. On PlantUML 1.2026.9, putting two multiline procedure calls on the same source line left the second call as visible text. Emit the grid boundary with the first procedure, then invoke the second on a separate line. Review the SVG for literal procedure names as well as syntax errors. [PlantUML preprocessing](https://plantuml.com/preprocessing)

## Render and review

Run `plantuml -tsvg` on the standalone `.puml` files and the composite. For a PNG preview, run `rsvg-convert --background-color white screen.svg -o screen.png` or use the project's existing renderer. Inspect the pane and screen outputs for clipped text, cramped groups, visual hierarchy, and consistency with the flow. Add meaningful Markdown alt text. Keep the source and output together under the project's existing diagram convention.
