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
