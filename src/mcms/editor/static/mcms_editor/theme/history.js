// @ts-check
/**
 * Undo and redo in the theme editor.
 *
 * The history keeps the working copy from before each previewed change.
 * Undo puts it back and asks the server for its CSS (the ``preview``
 * section); nothing is saved until **Save**.
 *
 * @module
 */

import { snapshot } from "../core/history.js";
import { queue, undoHistory } from "./dirty.js";
import { sendThemeOperation } from "./preview.js";
import { displayThemeItemProperties } from "./properties.js";
import { state } from "./state.js";
import { renderThemeTree, updateThemeTreeSelection } from "./tree.js";

/**
 * Restore the undo (or redo) target and show it.
 *
 * @param {"undo" | "redo"} direction
 */
async function restore(direction) {
  const target =
    direction === "undo" ? undoHistory.undoTarget() : undoHistory.redoTarget();
  if (!target) {
    return;
  }
  const previous = window.MCMS_THEME_EDITOR.theme;
  const before = snapshot(previous);
  window.MCMS_THEME_EDITOR.theme = JSON.parse(target);
  try {
    await sendThemeOperation({ section: "preview" }, { record: false });
  } catch (error) {
    window.MCMS_THEME_EDITOR.theme = previous;
    throw error;
  }
  if (direction === "undo") {
    undoHistory.undone(before);
  } else {
    undoHistory.redone(before);
  }
  showRestoredTheme();
}

/** Redraw the tree and the selected item's properties. */
function showRestoredTheme() {
  renderThemeTree();
  updateThemeTreeSelection();
  if (!state.selectedThemeItemType) {
    return;
  }
  try {
    displayThemeItemProperties(
      state.selectedThemeItemType,
      state.selectedThemeItem,
    );
  } catch (error) {
    // The item may not exist any more (e.g. an added token was undone).
    console.warn("Could not show the selected theme item:", error);
    const panel = document.querySelector(".properties-panel");
    if (panel) {
      panel.innerHTML = "";
    }
  }
}

/** Undo the last previewed change (after sending changes still waiting). */
export function undoTheme() {
  queue.flushScheduled();
  void queue.enqueue(() => restore("undo"));
}

/** Redo the last undone change. */
export function redoTheme() {
  queue.flushScheduled();
  void queue.enqueue(() => restore("redo"));
}
