---
kind: feature
status: draft
actors: [human, llm]
surfaces: [skill]
---

# Verify the implemented import

## Sub-features

- `feat.replay-import` (human, llm / skill) drives the interrupted job through recovery in the target product.
- `feat.record-outcomes` (llm / skill) reports each expected and observed result with its evidence.

## How to get to it

Open the target project in an agent session. Provide its launch command, a disposable fixture and the [accepted design](design-import.md).

> Use verify-user-flow to replay the interrupted import in the running app. Start at the library with no job ID. Record what you see before and after resuming.

## Driving it

1. Record the build, starting view, reset procedure and A's saved ID. Interrupt the import after A saves with B unavailable and C waiting.
2. Close and reopen the product. Find the job from the library, inspect A, select B's replacement and resume.
3. Reopen the finished job. Compare the count, identities and visible status with the acceptance case.
4. For each check, retain the replay steps, expected result, observation and evidence location. Include failures and subsequent retries.

## Gotchas

Record Pass for an observed match, Fail for a mismatch and Unrun with the reason for a missing observation.

A screenshot of three items alone cannot establish that A kept its ID.

This checkout has no runnable import product. The end-to-end replay requires a consuming project's build and fixture.
