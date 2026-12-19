// @ts-check
/**
 * Keyboard shortcuts of the editors, without the DOM (tested in Node).
 *
 * `Mod` below is Cmd on macOS and Ctrl elsewhere.
 *
 * | Shortcut | Command |
 * | --- | --- |
 * | Mod+Z | `undo` |
 * | Mod+Shift+Z, Ctrl+Y (not macOS) | `redo` |
 * | Mod+S | `save` |
 * | Mod+C | `copy` |
 * | Mod+V | `paste` |
 * | Mod+D | `duplicate` |
 * | Delete, Backspace | `delete` (the selected element) |
 * | Escape | `select-parent` |
 * | Alt+ArrowUp, Alt+ArrowDown | `move-up`, `move-down` |
 * | Enter, F2 | `edit-text` (on the canvas) |
 * | ? | `help` |
 *
 * @module
 */

/**
 * @typedef {"undo" | "redo" | "save" | "copy" | "paste" | "duplicate" |
 *   "delete" | "select-parent" | "move-up" | "move-down" | "edit-text" |
 *   "help"} Command
 */

/**
 * The parts of a keyboard event the shortcuts look at.
 *
 * @typedef {object} KeyPress
 * @property {string} key
 * @property {boolean} [ctrlKey]
 * @property {boolean} [metaKey]
 * @property {boolean} [shiftKey]
 * @property {boolean} [altKey]
 */

/** All shortcuts, for the help dialog: keys (``Mod`` = Ctrl or Cmd) and what they do. */
export const SHORTCUT_HELP = [
  ["Mod+Z", "Undo"],
  ["Mod+Shift+Z", "Redo"],
  ["Mod+S", "Save"],
  ["Mod+C", "Copy the selected element"],
  ["Mod+V", "Paste after the selected element"],
  ["Mod+D", "Duplicate the selected element"],
  ["Delete", "Delete the selected element"],
  ["Escape", "Select the parent element"],
  ["Alt+↑ / Alt+↓", "Move the selected element up or down"],
  ["Enter or F2", "Edit the selected element's text on the canvas"],
  ["?", "Show the shortcuts"],
];

/**
 * Return the editor command for a key press, or `null`.
 *
 * @param {KeyPress} press
 * @param {{ isMac?: boolean }} [platform]
 * @returns {Command | null}
 */
export function commandFor(press, platform = {}) {
  const isMac = platform.isMac ?? false;
  const mod = isMac ? press.metaKey : press.ctrlKey;
  const otherMod = isMac ? press.ctrlKey : press.metaKey;
  if (otherMod) {
    return null;
  }
  if (!mod) {
    return plainCommandFor(press);
  }
  if (press.altKey) {
    return null;
  }
  const key = press.key.toLowerCase();
  if (key === "z") {
    return press.shiftKey ? "redo" : "undo";
  }
  if (press.shiftKey) {
    return null;
  }
  if (key === "y" && !isMac) {
    return "redo";
  }
  /** @type {Record<string, Command>} */
  const plain = { s: "save", c: "copy", v: "paste", d: "duplicate" };
  return plain[key] ?? null;
}

/**
 * Commands of keys pressed without Ctrl or Cmd.
 *
 * @param {KeyPress} press
 * @returns {Command | null}
 */
function plainCommandFor(press) {
  if (press.altKey) {
    if (press.shiftKey) {
      return null;
    }
    if (press.key === "ArrowUp") {
      return "move-up";
    }
    if (press.key === "ArrowDown") {
      return "move-down";
    }
    return null;
  }
  if (press.key === "?") {
    return "help";
  }
  if (press.shiftKey) {
    return null;
  }
  /** @type {Record<string, Command>} */
  const keys = {
    Delete: "delete",
    Backspace: "delete",
    Escape: "select-parent",
    Enter: "edit-text",
    F2: "edit-text",
  };
  return keys[press.key] ?? null;
}

/** Commands of keys pressed without Ctrl or Cmd; dialogs keep these keys. */
export const PLAIN_COMMANDS = /** @type {ReadonlySet<Command>} */ (
  new Set([
    "delete",
    "select-parent",
    "move-up",
    "move-down",
    "edit-text",
    "help",
  ])
);

/** Commands that buttons and links keep (Enter presses the button). */
export const BUTTON_KEYS = /** @type {ReadonlySet<Command>} */ (
  new Set(["edit-text"])
);

/** Commands that still apply while typing in a field. */
export const FIELD_COMMANDS = /** @type {ReadonlySet<Command>} */ (
  new Set(["save"])
);

/**
 * Whether a command should run where the key was pressed.
 *
 * - In a field, undo, copy, paste and plain keys belong to the field (the
 *   browser's own text undo and clipboard); only `save` is taken over.
 * - Inside a dialog, plain keys (Escape, Delete, Enter…) belong to it.
 * - On a button or link, Enter presses it.
 *
 * @param {Command} command
 * @param {boolean} inField
 * @param {{onButton?: boolean, inDialog?: boolean}} [place]
 */
export function appliesTo(command, inField, place = {}) {
  if (inField) {
    return FIELD_COMMANDS.has(command);
  }
  if (place.inDialog && PLAIN_COMMANDS.has(command)) {
    return false;
  }
  return !(place.onButton && BUTTON_KEYS.has(command));
}
