// @ts-check
/**
 * The keyboard shortcuts dialog (the "?" button, or the ? key).
 *
 * The dialog (``#mcms-shortcuts``) lists the editor's shortcuts; it is in
 * the page template, so each editor lists its own.
 *
 * @module
 */

/** Open the shortcuts dialog. */
export function showShortcutHelp() {
  const dialog = /** @type {HTMLDialogElement | null} */ (
    document.getElementById("mcms-shortcuts")
  );
  if (dialog && !dialog.open) {
    dialog.showModal();
  }
}

/** Wire the "?" button and the dialog's close button. */
export function bindShortcutHelp() {
  document
    .getElementById("action-shortcuts")
    ?.addEventListener("click", showShortcutHelp);
  const dialog = /** @type {HTMLDialogElement | null} */ (
    document.getElementById("mcms-shortcuts")
  );
  dialog
    ?.querySelector("[data-close]")
    ?.addEventListener("click", () => dialog.close());
  // A click on the backdrop closes it too.
  dialog?.addEventListener("click", (event) => {
    if (event.target === dialog) {
      dialog.close();
    }
  });
}
