// @ts-check
/**
 * The text of the editors' save status, without the DOM (tested in Node).
 *
 * @module
 */

/** @typedef {import("./queue.js").QueueStatus} QueueStatus */

/**
 * What the status line shows.
 *
 * ``state`` is also set as ``data-state`` on the element, for styling.
 *
 * @typedef {{state: QueueStatus | "unsaved", text: string}} StatusView
 */

/**
 * Status of the page and layout editor, where every change is saved as a
 * draft as soon as it is sent.
 *
 * @param {QueueStatus} status
 * @param {Error | null} error The last failure, if any.
 * @returns {StatusView}
 */
export function describePageStatus(status, error) {
  switch (status) {
    case "waiting":
      return { state: status, text: "Unsaved changes" };
    case "saving":
      return { state: status, text: "Saving…" };
    case "error":
      return {
        state: status,
        text: `Not saved: ${error?.message || "the server refused the change"}`,
      };
    case "saved":
      return { state: status, text: "All changes saved" };
    default:
      return { state: "idle", text: "" };
  }
}

/**
 * Status of the theme editor, where changes are previews until **Save**.
 *
 * @param {QueueStatus} status Status of the theme editor's queue.
 * @param {Error | null} error The last failure, if any.
 * @param {boolean} unsaved Whether the theme differs from the saved one.
 * @param {boolean} saving Whether a save is under way.
 * @returns {StatusView}
 */
export function describeThemeStatus(status, error, unsaved, saving) {
  if (saving) {
    return { state: "saving", text: "Saving…" };
  }
  if (status === "error") {
    return describePageStatus(status, error);
  }
  if (unsaved || status === "waiting") {
    return { state: "unsaved", text: "Unsaved changes" };
  }
  return status === "idle"
    ? { state: "idle", text: "" }
    : { state: "saved", text: "All changes saved" };
}
