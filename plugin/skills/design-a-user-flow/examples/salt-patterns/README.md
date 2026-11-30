---
kind: process
status: active
---

# Salt component recipes

The recipes use a fictional document library. Copy the closest `.puml` recipe and adapt its content to your product. Run `plantuml -nometadata -tsvg *.puml` from this directory to regenerate the SVGs. Put reusable regions in local `.iuml` procedures when a pane and a full screen share them.

| Recipe | Native widgets and compositions | Files |
| --- | --- | --- |
| Navigation and page composition | Menu bar, tabs, tree, navigation pane, and content panel | [Source](navigation.puml) · [Render](navigation.svg) |
| Forms and decisions | Fields, checkboxes, radios, dropdown, filter toolbar, footer, and confirmation dialog | [Source](forms.puml) · [Render](forms.svg) |
| Data and feedback | Table, selection, disabled action, loading, empty, recovery, and success | [Source](states.puml) · [Render](states.svg) |
| Composed controls | Status chip, card, switch, segmented choice, progress, skeleton, pagination, splitter, toast, snackbar, and command palette | [Source](composed-controls.puml) · [Render](composed-controls.svg) |
| Transient panels | Drawer, anchored picker, tooltip, zoom toolbar, and schematic viewport | [Source](transient-panels.puml) · [Render](transient-panels.svg) |
| Batch review and editing | Selection scope, sortable header, editable cell, and partial batch failure | [Source](batch-and-grid.puml) · [Render](batch-and-grid.svg) |
| Searchable choice and reorder | Expanded combobox, scan strip, keyboard reorder, and editable range bounds | [Source](choose-and-reorder.puml) · [Render](choose-and-reorder.svg) |
| File intake and pre-submit review | File picker, drop alternative, per-file validation, answer summary, and partial intake | [Source](intake-and-review.puml) · [Render](intake-and-review.svg) |
| Folder access | Native picker handoff, access denial, and retained selection | [Source](folder-and-access.puml) · [Render](folder-and-access.svg) |
| Hierarchical selection | Treegrid, mixed parent state, and scoped batch actions | [Source](treegrid-selection.puml) · [Render](treegrid-selection.svg) |
| Interrupted work | Resumable import and stale edit with draft preservation | [Source](resume-and-conflict.puml) · [Render](resume-and-conflict.svg) |

## Behavior to specify in the handoff

- For batch actions, state whether selection covers the current page or all matching results, and say what happens when filters change. For inline editing, define entry and exit, which keys belong to the editor, and focus after save or cancel. Use a plain table for static data. Choose an interactive grid only when the task needs cell navigation or editing. [Carbon data table](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines) · [WAI grid](https://www.w3.org/WAI/ARIA/apg/patterns/grid/)
- For searchable choice, show the active suggestion separately from the committed value. For manual reorder, provide visible Move actions and keep focus on the moved item. Pair a range sketch with editable endpoints when exact values matter. [WAI combobox](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) · [WAI rearrangeable listboxes](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/examples/listbox-rearrangeable/) · [WAI multi-thumb slider](https://www.w3.org/WAI/ARIA/apg/patterns/slider-multithumb/)
- For file intake, show the normal chooser, accepted and rejected files, and recovery per file. For review before submit, show specific Change actions and preserve other answers on return. [GOV.UK file upload](https://design-system.service.gov.uk/components/file-upload/) · [GOV.UK check answers](https://design-system.service.gov.uk/patterns/check-answers/)
- For a folder picker, keep the user on the existing task after cancellation or denial. For hierarchical batch selection, specify whether a parent's selection includes collapsed children, and keep selection independent of focus and expansion. [WAI treegrid](https://www.w3.org/WAI/ARIA/apg/patterns/treegrid/)
- For interrupted work, distinguish already saved items from work that still needs attention. For stale edits, show the draft beside the current saved value and preserve it until the caller chooses how to proceed. Use the programmatic interface skill for the retry and revision contracts.

## Check what the sketch leaves open

Use the project's shipped screens or component catalog to identify the actual controls.

| Gap to check | What to add when the design depends on it |
| --- | --- |
| Overlap, clipping, and stacking | Draw overlays and anchored positions in SVG if exact geometry matters. Check popovers near edges, hit targets, and labels over content. |
| Resize, scroll, and responsive behavior | Sketch before and after states. Use HTML/CSS or the native toolkit when the decision depends on actual reflow, sticky regions, scrolling, or dragging. |
| Interaction and accessibility | Specify focus, selection, activation, announcements, keyboard alternatives, error recovery, and touch behavior in the flow. Confirm these in the running app. |
| Dense or changing content | Check long labels, no matches, loading, partial data, errors, and high item counts. Use representative fixtures to check overflow, truncation, and virtualization. |
| Domain-specific controls | Add a recipe when a project needs it. Calendar and schedule controls are useful when date selection or time zones affect the task. |
| Task recovery across sessions | Add a flow for interrupted imports, stale or offline edits, conflict resolution, or draft recovery when the product promises them. Show the relevant states separately from the screen composition. |

For a composed control, label its role and state when the stand-in could be mistaken for another control. Show a notification as a status region and a splitter as a resize affordance. The implementation handoff still names the project's actual component or native convention.
