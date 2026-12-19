// Tests of the panel search's matching (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  byName,
  matchesSearch,
  searchWords,
} from "../../../src/mcms/editor/static/mcms_editor/core/search.js";

test("words ignore case, dashes, underscores and spaces", () => {
  assert.deepEqual(searchWords("Align-Items_x  y"), [
    "align",
    "items",
    "x",
    "y",
  ]);
});

test("every word typed must appear in the name", () => {
  assert.ok(matchesSearch("align-items", "align items"));
  assert.ok(matchesSearch("Align Items", "ITEMS"));
  assert.ok(matchesSearch("text-muted", "text-mu"));
  assert.ok(!matchesSearch("text-muted", "text inverse"));
  assert.ok(matchesSearch("anything", "  "));
});

test("names sort alphabetically, ignoring case, numbers in order", () => {
  assert.deepEqual(["Text", "accent", "heading-10", "heading-2"].sort(byName), [
    "accent",
    "heading-2",
    "heading-10",
    "Text",
  ]);
});
