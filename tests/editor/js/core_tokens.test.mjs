// Tests of the token picker helpers (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  cssCustomProperties,
  tokenValues,
} from "../../../src/mcms/editor/static/mcms_editor/core/tokens.js";

const css = `:root{--color-text:#111;--color-accent: #06c;--space-md:1rem;
  --font-size-base:1rem;--radius-md:4px}
.button { color: var(--color-text); padding: var(--space-md); }
@media (min-width: 40rem) { :root { --space-md: 1.5rem; } }`;

test("cssCustomProperties lists declared names once, sorted", () => {
  assert.deepEqual(cssCustomProperties(css), [
    "color-accent",
    "color-text",
    "font-size-base",
    "radius-md",
    "space-md",
  ]);
  assert.deepEqual(cssCustomProperties(""), []);
});

test("tokenValues puts the tokens that suit the property first", () => {
  const names = cssCustomProperties(css);
  assert.deepEqual(tokenValues("background-color", names).slice(0, 2), [
    "var(--color-accent)",
    "var(--color-text)",
  ]);
  assert.equal(tokenValues("padding-inline", names)[0], "var(--space-md)");
  assert.equal(tokenValues("font-size", names)[0], "var(--font-size-base)");
  assert.equal(
    tokenValues("border-top-left-radius", names)[0],
    "var(--radius-md)",
  );
  assert.equal(tokenValues("unknown", names).length, names.length);
  assert.equal(tokenValues("", names)[0], "var(--color-accent)");
});
