---
title: UI patterns and platform references
kind: process
status: active
---

# UI patterns and platform references

Start with a shipped screen or component that serves the same task. Use its layout, controls, and visual tokens where they fit. If the project lacks a match, choose a familiar pattern from the target platform and record why it fits the task.

## Choose a pattern by the job

| Job | Pattern to consider | Decision to record |
| --- | --- | --- |
| Browse items and inspect one | List and detail panes | Say which pane owns selection, how it stays visible, and what opens on a narrow screen. |
| Keep work visible while editing its properties | Inspector or side panel | Say how to open, resize, or dismiss it, what remains selected, and where focus returns. |
| Switch among related views | Tabs or the platform's navigation control | State what each view preserves and how the selected view is indicated. |
| Run an action or change a setting | Labeled button for an action, standard toggle for an on/off setting | Clarify the result, disabled state, and any pending feedback. |
| Gather a decision that blocks the task | Dialog | Specify the initial focus, confirm and cancel behavior, and the return point. |
| Show progress or a recoverable error | Inline status, progress indicator, or error summary | State what changed, which data remains, and what the user can do next. |

For example, a drawing editor can put layers beside the canvas and place object properties in an inspector. At compact width, give layers or properties a dedicated view with a clear return to the same drawing and selection. Reuse the existing typography and spacing. Verify the primary action, selected item, and save or error feedback in both layouts.

## Specify the behavior a wireframe cannot show

- For batch actions, state whether selection covers the current page or all matching results, and say what happens when filters change. For inline editing, define entry and exit, which keys belong to the editor, and focus after save or cancel. Use a plain table for static data. Choose an interactive grid only when the task needs cell navigation or editing. [Carbon data table](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines) · [WAI grid](https://www.w3.org/WAI/ARIA/apg/patterns/grid/)
- For searchable choice, show the active suggestion separately from the committed value. For manual reorder, provide visible Move actions and keep focus on the moved item. Pair a range control with editable endpoints when exact values matter. [WAI combobox](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) · [WAI rearrangeable listboxes](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/examples/listbox-rearrangeable/) · [WAI multi-thumb slider](https://www.w3.org/WAI/ARIA/apg/patterns/slider-multithumb/)
- For file intake, show the normal chooser, accepted and rejected files, and recovery per file. For review before submit, show specific Change actions and preserve other answers on return. [GOV.UK file upload](https://design-system.service.gov.uk/components/file-upload/) · [GOV.UK check answers](https://design-system.service.gov.uk/patterns/check-answers/)
- For a folder picker, keep the user on the existing task after cancellation or denial. For hierarchical batch selection, specify whether a parent's selection includes collapsed children, and keep selection independent of focus and expansion. [WAI treegrid](https://www.w3.org/WAI/ARIA/apg/patterns/treegrid/)
- For interrupted work, distinguish already saved items from work that still needs attention. For stale edits, show the draft beside the current saved value and preserve it until the caller chooses how to proceed. Use `design-programmatic-interfaces` for the retry and revision contracts.

## Check what a wireframe leaves open

A wireframe shows placement and standard controls. Use the project's shipped screens or component catalog to identify the actual controls, then check these gaps when the design depends on them.

| Gap to check | What to settle in the design |
| --- | --- |
| Overlap, clipping, and stacking | Check popovers near edges, hit targets, and labels over content. If exact geometry decides the design, say so when handing the picture to Agent Practice Diagramming. |
| Resize, scroll, and responsive behavior | Describe the before and after states. If the decision depends on actual reflow, sticky regions, scrolling, or dragging, check it in a prototype or the native toolkit. |
| Interaction and accessibility | Specify focus, selection, activation, announcements, keyboard alternatives, error recovery, and touch behavior in the flow. Confirm these in the running app. |
| Dense or changing content | Check long labels, no matches, loading, partial data, errors, and high item counts. Use representative fixtures to check overflow, truncation, and virtualization. |
| Domain-specific controls | Calendar and schedule controls matter when date selection or time zones affect the task. |
| Task recovery across sessions | Add a flow for interrupted imports, stale or offline edits, conflict resolution, or draft recovery when the product promises them. Show those states apart from the screen composition. |

When a wireframe composes a control from simpler parts, label its role and state so it cannot be mistaken for another control. Show a notification as a status region and a splitter as a resize affordance. The implementation handoff still names the project's actual component or native convention.

## Consult the platform reference

| Surface | Where to look |
| --- | --- |
| Web | Use the project's design system for appearance and primitives. Use GOV.UK as an example of a documented component catalog and WAI patterns for widget semantics and keyboard behavior. [GOV.UK components](https://design-system.service.gov.uk/components/) · [WAI patterns](https://www.w3.org/WAI/ARIA/apg/patterns/) |
| Apple desktop and mobile | Consult the Human Interface Guidelines for available screen space, sidebars, split views, and platform layout. [Apple layouts](https://developer.apple.com/design/human-interface-guidelines/layout) · [Apple split views](https://developer.apple.com/design/human-interface-guidelines/split-views) |
| Android | Use adaptive navigation guidance to choose a compact or expanded layout. [Android layout and navigation patterns](https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns) |
| Linux desktop | Use the product toolkit's controls and follow its interaction conventions. GNOME documents common containers and controls. Qt Quick documents native control focus behavior. [GNOME Human Interface Guidelines](https://developer.gnome.org/hig/) · [Qt Quick Controls focus management](https://doc.qt.io/qt-6/qtquickcontrols-focus.html) |
| Windows | Use the product framework's controls. WinUI documents adaptive navigation and shows its controls in the WinUI Gallery. [Windows controls and patterns](https://learn.microsoft.com/en-us/windows/apps/design/controls/) · [WinUI NavigationView](https://learn.microsoft.com/en-us/windows/apps/design/controls/navigationview) |
| CLI and TUI | Start with the tool's shipped commands, help, and terminal conventions. |

## Inspect the real component and flow

Use existing Storybook stories or native previews to inspect component states in isolation. Run the complete flow on the supported device, browser, or terminal to check the behavior between components. [Storybook stories](https://storybook.js.org/docs/writing-stories)

Check the main task with realistic content and the states it can reach. Include loading, empty, or failed states when they affect the next action. Check representative compact layouts, text scaling or zoom, focus visibility, and touch target size. Where relevant, verify accessible names, contrast, status cues that work without color, and the reduced-motion setting. Use the [keyboard navigation reference](keyboard-navigation.md) for consistent focus and activation checks. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [W3C non-web accessibility guidance](https://www.w3.org/TR/wcag2ict/)
