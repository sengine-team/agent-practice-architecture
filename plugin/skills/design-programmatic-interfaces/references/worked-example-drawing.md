---
title: "Worked example: a layered drawing app"
kind: process
status: active
---

# Worked example: a layered drawing app

One product runs through every design and verification skill. A desktop drawing app stores layered vector artwork and freehand ink. It gains a pressure-sensitive pen and camera framing for previews. A second client must finish a half-done drawing after the app closes. Read the section for the skill in use.

## Module boundaries

The document module owns contents, revisions, edit rules, and undo history. UI gesture handling and API handlers both call its edit contract. UI selection stays in the UI. The preview service reads a document snapshot by ID and revision and renders it with an explicit camera. Document edits go through the owner, including undo where supported.

Test the edit contract with a controlled store. Apply a transform in the stated coordinate space to a known object, assert the updated geometry and revision, then submit an edit against the old revision and assert a conflict with no state change. Where undo is supported, undo via a second caller and verify both callers can read the restored geometry. Check that an older drawing still opens and that a preview identifies its source revision and camera.

## Programmatic interface

A fresh drawing client starts with a document ID. It retrieves revision R, layer and object IDs, transforms, and saved camera settings. It appends a path to a layer or submits stroke positions with pressure and time when those samples affect brush behavior. Define units, origins, and transform spaces such as object-local, layer, document, or world. Let the caller set camera framing for a preview and request the image for the resulting revision. Camera changes affect artwork geometry only when the contract explicitly defines such an edit.

A pen gesture in the UI commits through the same stroke operation. Verify the gesture using the normal UI and compare observable document state. Separately, give a fresh client the document ID, let it inspect, edit, and preview through the supported programmatic interface, then verify the returned revision and visible result. If undo is supported, exercise a cross-surface edit and undo. Include a stale revision test when the operation accepts a base revision.

## User flow

Draw a pressure-sensitive stroke in the UI. Show when the edit has saved and capture the document ID. After the app closes, a fresh client starts with that ID, retrieves the current revision, and finds the layer and stroke by their stable IDs. It can add a path or submit stroke samples with pressure and time where they matter, transform an object in a declared coordinate space, and request a preview tied to the resulting revision. Saving a camera into the drawing is an edit. Moving a personal viewport changes the user's view, and a preview can take its own temporary frame.

If the document changed before an edit landed, show the conflict and let the caller reload, inspect the new state, and decide whether to reapply the edit. Reopen the UI and verify retained content, the edited revision, transform, and preview framing. Where shared undo is supported, undo the client edit from the UI and verify the restored geometry through the programmatic interface.

## Work within the module

Identify the document owner, pen and camera adapters, and public consumer tests before editing. Check that old drawings still load and retain their content. If a new client must resume editing, exercise the supported interface with the saved document ID and revision. Check the affected stroke and camera inputs, stale revision handling, and the preview's source revision. When both entry points support undo, verify that they share the same history rules.

## Verification

Start with a disposable document with one layer, a known revision, and a fixed camera. Use the UI pen gesture to draw a path with pressure variation where supported, move the path, set the preview frame, save, and reopen. Check feedback, retained stroke data, layer membership, transformed geometry, and the preview frame.

On a reset copy, save a partial drawing from the UI and close it. Give a fresh direct client the document ID. Have it look up the revision, enumerate the layers and objects to find the stroke, and inspect its samples. Add a path, move the stroke in the declared coordinate space, set the same frame, and retrieve a preview tied to the saved revision. Compare the result with the equivalent edits through the UI. Assert the expected geometry, retained pressure or timing samples where significant, layer membership, revision, and frame. If revisions are checked, attempt a stale edit and assert a conflict and unchanged content before reloading and retrying. If undo is shared, undo an edit from the other surface and verify the restored content and revision behavior from both clients.
