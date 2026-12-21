// Tests of the theme file the editor exports (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  THEME_FORMAT,
  themeFile,
} from "../../../src/mcms/editor/static/mcms_editor/core/theme_file.js";

test("the file is named after the theme and carries its format", () => {
  const theme = {
    breakpoints: { md: "(min-width: 48rem)" },
    metadata: { identifier: "studio", name: "Studio" },
    tokens: {},
    effects: { lift: {} },
  };

  const file = themeFile(theme);
  const data = JSON.parse(file.text);

  assert.equal(file.name, "studio.json");
  assert.equal(data.mcms_theme_format, THEME_FORMAT);
  assert.equal("breakpoints" in data, false);
  assert.deepEqual(data.effects, { lift: {} });
  assert.equal(file.text.endsWith("\n"), true);
  // The working copy is not changed.
  assert.equal("breakpoints" in theme, true);
});
