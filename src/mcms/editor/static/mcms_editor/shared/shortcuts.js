// @ts-check
/**
 * Keyboard shortcuts (see ``core/keys.js`` for the list).
 *
 * @module
 */

import { appliesTo, commandFor } from "../core/keys.js";

/** @typedef {import("../core/keys.js").Command} Command */

const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

/**
 * Whether the event comes from a field the user types in.
 *
 * @param {EventTarget | null} target
 */
function isTypingTarget(target) {
  // Not ``instanceof Element``: the canvas frame has its own ``Element``.
  const element = /** @type {Element | null} */ (target);
  if (!element || element.nodeType !== Node.ELEMENT_NODE) {
    return false;
  }
  return Boolean(
    element.closest(
      "input, textarea, select, [contenteditable]:not([contenteditable='false'])",
    ),
  );
}

/**
 * Where the event comes from: a button or link, or inside a dialog.
 *
 * @param {EventTarget | null} target
 * @returns {{onButton: boolean, inDialog: boolean}}
 */
function placeOf(target) {
  const element = /** @type {Element | null} */ (target);
  if (!element || element.nodeType !== Node.ELEMENT_NODE) {
    return { onButton: false, inDialog: false };
  }
  return {
    onButton: Boolean(element.closest("button, a[href], summary")),
    inDialog: Boolean(element.closest("dialog, [role='dialog']")),
  };
}

/**
 * Run ``handlers`` for the shortcuts pressed in ``doc``.
 *
 * Call it again for the canvas document each time the canvas loads, since
 * key presses inside the canvas frame do not reach the editor's document.
 *
 * @param {Document} doc
 * @param {Partial<Record<Command, () => void>>} handlers
 */
export function bindShortcuts(doc, handlers) {
  doc.addEventListener("keydown", (event) => {
    const command = commandFor(event, { isMac });
    if (!command) {
      return;
    }
    const handler = handlers[command];
    if (
      !handler ||
      !appliesTo(command, isTypingTarget(event.target), placeOf(event.target))
    ) {
      return;
    }
    // Selected text (e.g. in the event console) is copied as text.
    if (command === "copy" && doc.getSelection()?.toString()) {
      return;
    }
    event.preventDefault();
    handler();
  });
}
