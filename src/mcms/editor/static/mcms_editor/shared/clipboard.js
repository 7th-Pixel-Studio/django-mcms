// @ts-check
/**
 * The editor clipboard: a copied branch of a tree.
 *
 * It is kept in the browser's local storage, so a branch copied in one page
 * or layout can be pasted into another (also in another tab). Where storage
 * is not available it lives in memory, for this page only. It is not the
 * system clipboard: copying text in a field is left to the browser.
 *
 * @module
 */

/** @typedef {import("../core/tree.js").StoredTree} StoredTree */

/** Local storage key of the clipboard. */
export const CLIPBOARD_KEY = "mcms-editor-clipboard";

/** @type {StoredTree | null} */
let memory = null;

/**
 * Keep ``branch`` as the copied branch.
 *
 * @param {StoredTree} branch
 */
export function writeClipboard(branch) {
  memory = branch;
  try {
    window.localStorage.setItem(CLIPBOARD_KEY, JSON.stringify(branch));
  } catch {
    // Storage is full or blocked: the copy stays in memory.
  }
}

/** @returns {StoredTree | null} The copied branch, if any. */
export function readClipboard() {
  try {
    const stored = window.localStorage.getItem(CLIPBOARD_KEY);
    if (stored) {
      const branch = JSON.parse(stored);
      if (branch && typeof branch === "object" && branch.tree) {
        return branch;
      }
    }
  } catch {
    // Unreadable or blocked storage: fall back to memory.
  }
  return memory;
}
