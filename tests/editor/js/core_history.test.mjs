// Tests of the undo history (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  History,
  snapshot,
} from "../../../src/mcms/editor/static/mcms_editor/core/history.js";

test("undo and redo walk back and forth", () => {
  const history = new History();
  assert.equal(history.canUndo, false);
  history.record("A", "B");
  history.record("B", "C");

  assert.equal(history.undoTarget(), "B");
  history.undone("C");
  assert.equal(history.undoTarget(), "A");
  assert.equal(history.redoTarget(), "C");
  history.undone("B");
  assert.equal(history.canUndo, false);
  assert.equal(history.undoTarget(), null);

  assert.equal(history.redoTarget(), "B");
  history.redone("A");
  assert.equal(history.redoTarget(), "C");
  history.redone("B");
  assert.equal(history.canRedo, false);
  assert.equal(history.undoTarget(), "B");
});

test("a change that changed nothing is not recorded", () => {
  const history = new History();
  assert.equal(history.record("A", "A"), false);
  assert.equal(history.canUndo, false);
});

test("a new change clears redo", () => {
  const history = new History();
  history.record("A", "B");
  history.undone("B");
  assert.equal(history.canRedo, true);
  history.record("A", "X");
  assert.equal(history.canRedo, false);
});

test("the oldest changes are dropped beyond the limit", () => {
  const history = new History({ limit: 2 });
  history.record("1", "2");
  history.record("2", "3");
  history.record("3", "4");
  history.undone("4");
  history.undone("3");
  assert.equal(history.canUndo, false);
  assert.equal(history.redoTarget(), "3");
});

test("undone and redone with nothing to do change nothing", () => {
  let calls = 0;
  const history = new History({ onChange: () => calls++ });
  history.undone("X");
  history.redone("X");
  assert.equal(calls, 0);
  assert.equal(history.canRedo, false);
});

test("clear forgets everything and tells the listener", () => {
  let calls = 0;
  const history = new History({ onChange: () => calls++ });
  history.record("A", "B");
  history.clear();
  assert.equal(history.canUndo, false);
  assert.equal(calls, 2);
});

test("snapshot ignores key order but not array order", () => {
  assert.equal(
    snapshot({ b: 1, a: { d: [2, 1], c: null } }),
    snapshot({ a: { c: null, d: [2, 1] }, b: 1 }),
  );
  assert.notEqual(snapshot([1, 2]), snapshot([2, 1]));
  assert.equal(snapshot("text"), '"text"');
});
