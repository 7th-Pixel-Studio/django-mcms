// Tests of "Preview as" (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  groupNames,
  previewChoices,
  shownFor,
} from "../../../src/mcms/editor/static/mcms_editor/core/access.js";

test("group names are split on commas", () => {
  assert.deepEqual(groupNames(" Members, Gold ,,"), ["Members", "Gold"]);
  assert.deepEqual(groupNames(undefined), []);
});

test("editing shows everything", () => {
  for (const audience of ["guests", "staff", "groups", "condition"]) {
    assert.equal(shownFor(audience, "", ""), true, audience);
  }
});

test("each kind of visitor sees what the server would show", () => {
  const cases = [
    ["guests", "", "guest", true],
    ["guests", "", "signed_in", false],
    ["signed_in", "", "guest", false],
    ["signed_in", "", "group:Gold", true],
    ["staff", "", "signed_in", false],
    ["staff", "", "staff", true],
    ["groups", "Members, Gold", "group:Gold", true],
    ["groups", "Members", "group:Gold", false],
    ["groups", "Members", "staff", false],
    ["condition", "", "signed_in", false],
    ["everyone", "", "guest", true],
  ];
  for (const [audience, groups, choice, expected] of cases) {
    assert.equal(
      shownFor(audience, groups, choice),
      expected,
      `${audience} ${choice}`,
    );
  }
});

test("the choices offer each group", () => {
  const values = previewChoices(["Gold"]).map(([value]) => value);
  assert.deepEqual(values, ["", "guest", "signed_in", "staff", "group:Gold"]);
});
