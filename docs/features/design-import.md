---
kind: feature
status: active
last_verified: 2026-12-11
actors: [human, llm]
surfaces: [skill]
---

# Request a resumable import design

## Sub-features

- `feat.design-resume` (human, llm / skill) gives the implementer an action trace and acceptance checks for an interrupted import.

## How to get to it

Start an agent session with the architecture skills available. Give the agent the target product's entry point and fixture.

> Use design-a-user-flow to design a resumable file import. A has saved, B needs a replacement, and C is waiting. I reopen at the library without an import ID. Show how I finish and what to check in the running app.

## Driving it

1. Look for a route from the library to the interrupted job. The user must be able to identify the job from its status and saved count.
2. At the detail view, check that the design shows one of three saved and lets the user inspect A before replacing B's source.
3. Follow Resume through completion and reopen the result. The acceptance case should require one item each for A, B and C, with A's original saved ID.
4. Pass the fixture, actions and expected results to the implementer. Keep the cases with the active spec or plan, or return them with a standalone design.

## Gotchas

A direct link to the interrupted job skips the discovery step.

Keep the original saved ID in the fixture so the verifier can detect a replacement even if the final count is correct.
