// Tests of ObjectEditor's DOM-free helpers (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import { ObjectEditor } from "../../../src/mcms/editor/static/mcms_editor/widgets/object_editor.js";

test("isPlainObject", () => {
  assert.equal(ObjectEditor.isPlainObject({ a: 1 }), true);
  assert.equal(ObjectEditor.isPlainObject([]), false);
  assert.equal(ObjectEditor.isPlainObject(null), false);
  assert.equal(ObjectEditor.isPlainObject("x"), false);
});

test("detectType", () => {
  assert.equal(ObjectEditor.detectType("x"), "string");
  assert.equal(ObjectEditor.detectType(1.5), "number");
  assert.equal(ObjectEditor.detectType(true), "boolean");
  assert.equal(ObjectEditor.detectType({}), "object");
});

test("convertValue between types", () => {
  assert.equal(ObjectEditor.convertValue("12", "number"), 12);
  assert.equal(ObjectEditor.convertValue(5, "string"), "5");
  assert.deepEqual(ObjectEditor.convertValue("x", "object"), {});
});

test("lists keep their type (C48)", () => {
  assert.equal(ObjectEditor.detectType([1, 2]), "list");
  assert.deepEqual(ObjectEditor.convertValue(["-title"], "list"), ["-title"]);
  assert.deepEqual(ObjectEditor.convertValue('["a", 1]', "list"), ["a", 1]);
  assert.deepEqual(ObjectEditor.convertValue("not json", "list"), []);
});

test("parseList accepts only JSON arrays", () => {
  assert.deepEqual(ObjectEditor.parseList('[{"field": "title"}]'), [
    { field: "title" },
  ]);
  assert.equal(ObjectEditor.parseList('{"a": 1}'), null);
  assert.equal(ObjectEditor.parseList("[1,"), null);
  assert.equal(ObjectEditor.parseList(""), null);
});
