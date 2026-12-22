---
title: Keyboard navigation and focus consistency
kind: process
status: active
---

# Keyboard navigation and focus consistency

Give comparable controls predictable keys and focus behavior across the product. Maintain one canonical map for app-managed shortcuts. Follow the target platform and widget conventions for standard navigation.

## Document keyboard ownership and focus

- Record each action's key, scope, context, precedence, repeat behavior, and discoverable label. Cover the same action across comparable views and explain any intentional differences.
- Leave platform, browser, and assistive-technology shortcuts available. Give the focused editor its normal caret, selection, and text-entry keys. Keep app shortcuts out of input-method composition. Allow focused native controls to handle their own activation.
- Document focus on entry, between controls, and within each composite control. Keep focus visible and distinct from selection. On the web, Tab and Shift+Tab travel between controls and arrow keys move within composites that use that convention. [WAI keyboard interface guidance](https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/)
- Define where focus goes after dismissal, removal, or a layout change. Return to the opener by default. Choose a logical destination when the opener disappears or the task moves to a new control. [WAI modal dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/)

## Test the same task across comparable views

1. Start with the same kind of list in two views. Reach it through the standard focus path. Move to the next item and activate it with the same keys in both views. Assert the focus target, selection, and action separately.
2. Open a dialog or inspector and dismiss it with the documented key. Assert that focus returns. Repeat after removing the opener or collapsing its pane, and check the specified fallback.
3. Repeat with a text field focused and during input-method composition. Assert that typing and caret movement work, and that disallowed shortcuts do not fire. Check a held navigation key and a held destructive action against the documented repeat policy.
4. Run the scenario in the required browser, desktop, terminal, or mobile keyboard environment. Verify shortcut conflicts and visible focus there. On touch products, exercise the supported touch path and test external keyboard navigation where the product supports it. Use the platform accessibility tools to inspect relevant roles, names, and announcements. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Android accessibility testing](https://developer.android.com/guide/topics/ui/accessibility/testing)

For example, on a supported Windows and NVDA setup, focus a queue row and press NVDA+Tab. Verify that NVDA announces the focused row and the app neither moves focus nor changes the row. Choose a command in the supported assistive technology that exercises the keys or focus behavior under review. [NVDA command reference](https://www.nvaccess.org/files/nvda/documentation/keyCommands.html)
