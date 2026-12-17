// @ts-check
/**
 * Saving in the page and layout editor: the save queue, the undo history,
 * the status line and the leave warning.
 *
 * Every tree operation is saved as a draft as soon as the server accepts it.
 * The queue sends operations one at a time; field edits wait a moment first
 * (see ``core/queue.js``). The history keeps the stored tree from before each
 * change (see ``core/history.js``).
 *
 * @module
 */

import { History } from "../core/history.js";
import { SaveQueue } from "../core/queue.js";
import { describePageStatus } from "../core/status.js";
import {
  showHistory,
  showStatus,
  warnBeforeLeaving,
} from "../shared/status.js";
import { storedTree } from "./context.js";

export const statusElement = document.getElementById("save-status");
export const undoButton = document.getElementById("action-undo");
export const redoButton = document.getElementById("action-redo");

/**
 * The last tree the server returned, as a JSON string (a history snapshot).
 *
 * Only operations change it, once the server has accepted them.
 */
export const tracked = { tree: JSON.stringify(storedTree) };

/** A short message shown instead of the status, and when it ends. */
let flash = { text: "", until: 0 };

/** Show the current status and history in the header. */
export function refreshSaving() {
  if (Date.now() < flash.until) {
    showStatus(statusElement, { state: "saved", text: flash.text });
  } else {
    showStatus(
      statusElement,
      describePageStatus(queue.status, queue.lastError),
    );
  }
  showHistory(undoHistory, undoButton, redoButton);
}

/**
 * Show ``text`` in the status line for a moment (e.g. "Copied").
 *
 * @param {string} text
 */
export function flashStatus(text) {
  const duration = 2000;
  flash = { text, until: Date.now() + duration };
  refreshSaving();
  setTimeout(refreshSaving, duration + 50);
}

export const undoHistory = new History({ onChange: refreshSaving });

export const queue = new SaveQueue({
  onChange: () => {
    // News from the queue replaces a short message such as "Copied".
    flash = { text: "", until: 0 };
    refreshSaving();
  },
});

warnBeforeLeaving(() => queue.busy || queue.status === "error");

refreshSaving();
