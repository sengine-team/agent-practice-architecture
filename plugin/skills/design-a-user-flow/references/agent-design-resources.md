---
title: Agent-readable design references
kind: process
status: active
---

# Agent-readable design references

Start with the project's components, examples, tokens, shipped screens, and public platform guidance. Follow the [UI patterns reference](ui-patterns.md) for platform sources. This workflow works from files and public documentation. It requires no external design editor, account, connector, or upload.

The table shows examples. For any other design system or toolkit, start with the project's own component documentation and check the official guidance for the version it uses.

| Existing project setup | Optional lookup | What it supplies |
| --- | --- | --- |
| Storybook | [Storybook AI and MCP documentation](https://storybook.js.org/docs/ai) | The project's real components and stories through manifests or its configured MCP server. The supported tools vary by framework. |
| shadcn/ui | [Project-aware skill](https://ui.shadcn.com/docs/skills) and [registry MCP](https://ui.shadcn.com/docs/mcp) | Component discovery, composition rules, and examples for the project's configured registry. Use the docs for lookup when a connector is unavailable. |
| IBM Carbon | [Carbon documentation and MCP](https://www.carbondesignsystem.com/getting-started/carbon-mcp/overview) and [Carbon Builder skill](https://www.carbondesignsystem.com/getting-started/carbon-mcp/onboarding-and-setup) | Carbon-specific components, tokens, and code. Public docs are available independently. The remote MCP requires IBMid. |
| Web interface audit | [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/blob/main/AGENTS.md) | A browser-focused review checklist for interaction, accessibility, content, and performance. Apply only the checks relevant to the project. |

Use an existing agent integration when it helps answer a project-specific question. Treat code and local tests as evidence of what the installed version does. A component catalog can inform the design. The running product gives the evidence for keyboard behavior and task completion.
