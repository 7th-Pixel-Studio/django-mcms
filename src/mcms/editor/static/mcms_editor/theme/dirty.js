// @ts-check
/**
 * Unsaved changes in the theme editor: the request queue, the undo history,
 * the status line, the title marker and the leave warning.
 *
 * Changes in the theme editor are previews of a working copy until **Save**.
 * The queue sends previews one at a time, each with the working copy the
 * previous one returned, so no change is lost (see ``core/queue.js``). The
 * theme has unsaved changes while previews are waiting or the working copy
 * differs from the last saved theme.
 *
 * @module
 */

import { History, snapshot } from "../core/history.js";
import { SaveQueue } from "../core/queue.js";
import { describeThemeStatus } from "../core/status.js";
import {
  showHistory,
  showStatus,
  warnBeforeLeaving,
} from "../shared/status.js";
import { saveButton, theme as initialTheme } from "./context.js";
import { state } from "./state.js";

export const statusElement = document.getElementById("save-status");
export const undoButton = document.getElementById("action-undo");
export const redoButton = document.getElementById("action-redo");

/** The last saved theme (a snapshot) and whether a save is under way. */
export const saved = { theme: snapshot(initialTheme), saving: false };

/** The editor's working copy of the theme. */
export function currentTheme() {
  return window.MCMS_THEME_EDITOR?.theme ?? initialTheme;
}

/** Whether leaving now would lose changes. */
export function hasUnsavedChanges() {
  return queue.busy || snapshot(currentTheme()) !== saved.theme;
}

/** Update the status line, the title marker and the undo and redo buttons. */
export function refreshThemeSaving() {
  state.isDirty = hasUnsavedChanges();
  if (window.MCMS_THEME_EDITOR) {
    window.MCMS_THEME_EDITOR.isDirty = state.isDirty;
  }
  if (saveButton) {
    /** @type {HTMLButtonElement} */ (saveButton).disabled = false;
  }
  updateThemeTitle();
  showStatus(
    statusElement,
    describeThemeStatus(
      queue.status,
      queue.lastError,
      state.isDirty,
      saved.saving,
    ),
  );
  showHistory(undoHistory, undoButton, redoButton);
}

/** Called when the user changes something (before its preview is sent). */
export function markThemeDirty() {
  refreshThemeSaving();
}

/** Called after saving. */
export function clearThemeDirty() {
  refreshThemeSaving();
}

/** Mark the title with ``*`` while there are unsaved changes. */
export function updateThemeTitle() {
  const brand = document.querySelector(".editor-brand span");

  if (!brand) {
    return;
  }

  const title = brand.textContent.replace(/\s*\*$/, "");

  brand.textContent = state.isDirty ? `${title} *` : title;
}

export const undoHistory = new History({ onChange: refreshThemeSaving });

export const queue = new SaveQueue({ onChange: refreshThemeSaving });

warnBeforeLeaving(hasUnsavedChanges);
