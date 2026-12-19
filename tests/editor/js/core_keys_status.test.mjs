// Tests of the shortcuts and status text (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  appliesTo,
  commandFor,
} from "../../../src/mcms/editor/static/mcms_editor/core/keys.js";
import {
  describePageStatus,
  describeThemeStatus,
} from "../../../src/mcms/editor/static/mcms_editor/core/status.js";

test("Ctrl shortcuts on Windows and Linux", () => {
  assert.equal(commandFor({ key: "z", ctrlKey: true }), "undo");
  assert.equal(commandFor({ key: "Z", ctrlKey: true, shiftKey: true }), "redo");
  assert.equal(commandFor({ key: "y", ctrlKey: true }), "redo");
  assert.equal(commandFor({ key: "s", ctrlKey: true }), "save");
  assert.equal(commandFor({ key: "c", ctrlKey: true }), "copy");
  assert.equal(commandFor({ key: "v", ctrlKey: true }), "paste");
  assert.equal(commandFor({ key: "d", ctrlKey: true }), "duplicate");
});

test("Cmd shortcuts on macOS", () => {
  const mac = { isMac: true };
  assert.equal(commandFor({ key: "z", metaKey: true }, mac), "undo");
  assert.equal(
    commandFor({ key: "z", metaKey: true, shiftKey: true }, mac),
    "redo",
  );
  assert.equal(commandFor({ key: "y", metaKey: true }, mac), null);
  assert.equal(commandFor({ key: "z", ctrlKey: true }, mac), null);
});

test("plain keys", () => {
  assert.equal(commandFor({ key: "Delete" }), "delete");
  assert.equal(commandFor({ key: "Backspace" }), "delete");
  assert.equal(commandFor({ key: "Escape" }), "select-parent");
  assert.equal(commandFor({ key: "Enter" }), "edit-text");
  assert.equal(commandFor({ key: "F2" }), "edit-text");
  assert.equal(commandFor({ key: "?", shiftKey: true }), "help");
  assert.equal(commandFor({ key: "ArrowUp", altKey: true }), "move-up");
  assert.equal(commandFor({ key: "ArrowDown", altKey: true }), "move-down");
  assert.equal(
    commandFor({ key: "ArrowDown", altKey: true }, { isMac: true }),
    "move-down",
  );
});

test("other key presses are not shortcuts", () => {
  assert.equal(commandFor({ key: "z" }), null);
  assert.equal(commandFor({ key: "ArrowUp" }), null);
  assert.equal(
    commandFor({ key: "ArrowUp", altKey: true, shiftKey: true }),
    null,
  );
  assert.equal(commandFor({ key: "Enter", shiftKey: true }), null);
  assert.equal(commandFor({ key: "Delete", ctrlKey: true }), null);
  assert.equal(commandFor({ key: "z", ctrlKey: true, altKey: true }), null);
  assert.equal(commandFor({ key: "z", ctrlKey: true, metaKey: true }), null);
  assert.equal(commandFor({ key: "c", ctrlKey: true, shiftKey: true }), null);
  assert.equal(commandFor({ key: "q", ctrlKey: true }), null);
});

test("in a field only save is taken over", () => {
  assert.equal(appliesTo("save", true), true);
  assert.equal(appliesTo("undo", true), false);
  assert.equal(appliesTo("paste", true), false);
  assert.equal(appliesTo("delete", true), false);
  assert.equal(appliesTo("undo", false), true);
});

test("buttons keep Enter and dialogs keep plain keys", () => {
  assert.equal(appliesTo("edit-text", false, { onButton: true }), false);
  assert.equal(appliesTo("delete", false, { onButton: true }), true);
  assert.equal(appliesTo("select-parent", false, { inDialog: true }), false);
  assert.equal(appliesTo("delete", false, { inDialog: true }), false);
  assert.equal(appliesTo("undo", false, { inDialog: true }), true);
});

test("page status text", () => {
  assert.deepEqual(describePageStatus("idle", null), {
    state: "idle",
    text: "",
  });
  assert.equal(describePageStatus("waiting", null).text, "Unsaved changes");
  assert.equal(describePageStatus("saving", null).text, "Saving…");
  assert.equal(describePageStatus("saved", null).text, "All changes saved");
  assert.equal(
    describePageStatus("error", new Error("Layout missing")).text,
    "Not saved: Layout missing",
  );
  assert.match(describePageStatus("error", null).text, /^Not saved: /);
});

test("theme status text", () => {
  assert.equal(
    describeThemeStatus("saved", null, true, false).text,
    "Unsaved changes",
  );
  assert.equal(describeThemeStatus("saving", null, true, true).text, "Saving…");
  assert.equal(
    describeThemeStatus("saved", null, false, false).text,
    "All changes saved",
  );
  assert.equal(describeThemeStatus("idle", null, false, false).text, "");
  assert.equal(
    describeThemeStatus("error", new Error("bad token"), true, false).text,
    "Not saved: bad token",
  );
  assert.equal(
    describeThemeStatus("waiting", null, false, false).state,
    "unsaved",
  );
});
