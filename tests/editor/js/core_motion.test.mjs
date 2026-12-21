// Tests of the animation and effect rules (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  byKeyframe,
  isKeyframe,
  isMotionDuration,
  isMotionName,
  toggleEffect,
} from "../../../src/mcms/editor/static/mcms_editor/core/motion.js";

test("durations are empty or a number with ms or s", () => {
  for (const value of ["", "600ms", "0.6s", "1s", "150ms"]) {
    assert.equal(isMotionDuration(value), true, value);
  }
  for (const value of ["600", "fast", "-1s", "1 s", "1s;color:red"]) {
    assert.equal(isMotionDuration(value), false, value);
  }
});

test("names use lowercase letters, digits and dashes", () => {
  assert.equal(isMotionName("rise-in"), true);
  assert.equal(isMotionName("fade2"), true);
  assert.equal(isMotionName("Rise"), false);
  assert.equal(isMotionName("-rise"), false);
  assert.equal(isMotionName("rise in"), false);
});

test("keyframes are from, to or percentages", () => {
  assert.equal(isKeyframe("from"), true);
  assert.equal(isKeyframe("50%"), true);
  assert.equal(isKeyframe("0%, 100%"), true);
  assert.equal(isKeyframe("middle"), false);
  assert.equal(isKeyframe("50"), false);
});

test("keyframes sort in the order they play", () => {
  assert.deepEqual(["to", "50%", "from", "25%, 75%"].sort(byKeyframe), [
    "from",
    "25%, 75%",
    "50%",
    "to",
  ]);
});

test("effects keep the theme's order; unknown ones stay at the end", () => {
  const order = ["glass", "glow", "lift"];
  assert.deepEqual(toggleEffect([], "lift", true, order), ["lift"]);
  assert.deepEqual(toggleEffect(["lift"], "glass", true, order), [
    "glass",
    "lift",
  ]);
  assert.deepEqual(toggleEffect(["old", "lift"], "glow", true, order), [
    "glow",
    "lift",
    "old",
  ]);
  assert.deepEqual(toggleEffect(["glass", "lift"], "glass", false, order), [
    "lift",
  ]);
});
