// @ts-check
/**
 * The save status line, the undo and redo buttons, and the leave warning,
 * shared by the page and theme editors.
 *
 * @module
 */

/** @typedef {import("../core/status.js").StatusView} StatusView */

/**
 * Show ``view`` in the status element (``#save-status``).
 *
 * @param {HTMLElement | null} element
 * @param {StatusView} view
 */
export function showStatus(element, view) {
  if (!element) {
    return;
  }
  element.textContent = view.text;
  element.dataset.state = view.state;
  element.title = view.text;
}

/**
 * Enable or disable the undo and redo buttons.
 *
 * @param {{canUndo: boolean, canRedo: boolean}} history
 * @param {HTMLElement | null} undoButton
 * @param {HTMLElement | null} redoButton
 */
export function showHistory(history, undoButton, redoButton) {
  if (undoButton) {
    /** @type {HTMLButtonElement} */ (undoButton).disabled = !history.canUndo;
  }
  if (redoButton) {
    /** @type {HTMLButtonElement} */ (redoButton).disabled = !history.canRedo;
  }
}

/**
 * Ask before leaving the page while ``hasUnsavedChanges()`` is true.
 *
 * The browser shows its own wording; the message cannot be changed.
 *
 * @param {() => boolean} hasUnsavedChanges
 */
export function warnBeforeLeaving(hasUnsavedChanges) {
  window.addEventListener("beforeunload", (event) => {
    if (!hasUnsavedChanges()) {
      return;
    }
    event.preventDefault();
    // Older browsers need returnValue set as well.
    event.returnValue = "";
  });
}
