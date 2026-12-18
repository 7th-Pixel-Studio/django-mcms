// Tests of the editor's DOM-free value helpers (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  choiceValue,
  coerceValue,
  formatPropertyName,
  getIdentifierLabel,
  isValidThemePropertyIdentifier,
  isValidThemeTokenIdentifier,
  normalizeColorValue,
  numberFieldValue,
} from "../../../src/mcms/editor/static/mcms_editor/core/values.js";

test("formatPropertyName", () => {
  assert.equal(formatPropertyName("font_size"), "Font Size");
  assert.equal(formatPropertyName("name"), "Name");
});

test("coerceValue keeps the original type", () => {
  assert.equal(coerceValue("true", false), true);
  assert.equal(coerceValue("false", true), false);
  assert.equal(coerceValue("12", 3), 12);
  assert.equal(coerceValue("abc", 3), 3);
  assert.equal(coerceValue("text", "old"), "text");
});

test("getIdentifierLabel", () => {
  assert.equal(getIdentifierLabel("color.accent"), "accent");
  assert.equal(getIdentifierLabel("button"), "button");
  assert.equal(getIdentifierLabel(""), "");
  assert.equal(getIdentifierLabel(null), "");
});

test("normalizeColorValue accepts six-digit hex with or without #", () => {
  assert.equal(normalizeColorValue("#AABBCC"), "#aabbcc");
  assert.equal(normalizeColorValue(" aabbcc "), "#aabbcc");
  assert.equal(normalizeColorValue("#abc"), null);
  assert.equal(normalizeColorValue(12), null);
});

test("token identifiers allow digits after the group (ADR-008 amendment)", () => {
  assert.equal(isValidThemeTokenIdentifier("space.2xl"), true);
  assert.equal(isValidThemeTokenIdentifier("color.text-muted"), true);
  assert.equal(isValidThemeTokenIdentifier("2xl.space"), false);
  assert.equal(isValidThemeTokenIdentifier("color..x"), false);
  assert.equal(isValidThemeTokenIdentifier("color.x y"), false);
});

test("style property identifiers", () => {
  assert.equal(isValidThemePropertyIdentifier("background-color"), true);
  assert.equal(isValidThemePropertyIdentifier("button--ghost"), true);
  assert.equal(isValidThemePropertyIdentifier("bad name"), false);
});

test("choiceValue gives back the typed value of an option", () => {
  assert.equal(choiceValue("2", [1, 2, 3]), 2);
  assert.equal(choiceValue("draft", ["draft", "published"]), "draft");
  assert.equal(choiceValue("true", [true, false]), true);
  assert.equal(choiceValue("x", [1]), "x");
  assert.equal(choiceValue("x", undefined), "x");
});

test("number fields take a number or a data expression", () => {
  assert.deepEqual(numberFieldValue(" 12 ", { integer: true }), {
    valid: true,
    value: 12,
  });
  assert.deepEqual(numberFieldValue("-3"), { valid: true, value: -3 });
  assert.deepEqual(numberFieldValue("2.5"), { valid: true, value: 2.5 });
  assert.deepEqual(numberFieldValue("--page.pages--", { integer: true }), {
    valid: true,
    value: "--page.pages--",
  });
  assert.deepEqual(numberFieldValue(""), { valid: true, value: null });
  assert.equal(numberFieldValue("2.5", { integer: true }).valid, false);
  assert.equal(numberFieldValue("ten").valid, false);
  assert.equal(numberFieldValue("--").valid, false);
  assert.equal(numberFieldValue("1e999").valid, false);
});
