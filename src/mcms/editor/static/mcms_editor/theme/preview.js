// @ts-check
/**
 * Compiling previews and saving the theme through the theme endpoint.
 *
 * Every request goes through the queue in ``dirty.js``; the body is built
 * when the request is sent, from the working copy the previous request
 * returned.
 *
 * @module
 */

import { snapshot } from "../core/history.js";
import { renderCanvas, replaceCanvasThemeCSS } from "./canvas.js";
import { csrfToken, previewUrl, themeId } from "./context.js";
import {
  hasUnsavedChanges,
  queue,
  refreshThemeSaving,
  saved,
  undoHistory,
} from "./dirty.js";

/** How long a change waits before its preview is compiled (ms). */
export const PREVIEW_DELAY = 500;

/**
 * Send one theme operation now (call it from a queue task) and apply the
 * returned working copy and CSS.
 *
 * @param {Record<string, any>} operation The request body (``section`` and
 *   its data); the working copy is added here.
 * @param {{record: boolean}} options Whether to record the change for undo.
 * @returns {Promise<any>} The server's answer (``theme`` and ``css``).
 * @throws {Error} If the request failed or the server refused it.
 */
export async function sendThemeOperation(operation, options) {
  /** @type {any} */
  let data;
  try {
    if (!previewUrl) {
      throw new Error("The theme preview URL is not configured.");
    }
    operation["theme"] = window.MCMS_THEME_EDITOR.theme;

    const response = await fetch(
      `${previewUrl}${window.MCMS_THEME_EDITOR.themeId}/`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify(operation),
      },
    );

    data = await response.json();

    if (data.events) {
      window.MCMSEventConsole?.addEvents(data.events);
    }

    if (!response.ok) {
      throw new Error(data.error || "Theme preview compilation failed.");
    }
  } catch (error) {
    console.error("Theme operation failed:", error);
    throw error;
  }

  const before = snapshot(window.MCMS_THEME_EDITOR.theme);
  window.MCMS_THEME_EDITOR.theme = data.theme;
  replaceCanvasThemeCSS(data.css ?? "");
  if (options.record) {
    undoHistory.record(before, snapshot(data.theme));
  }
  return data;
}

/**
 * Compile a preview after ``waitTime`` ms; a newer change to the same item
 * replaces a waiting one.
 *
 * @param {string} identifier The changed item.
 * @param {Record<string, any>} operation
 * @param {number} [waitTime]
 */
export function schedulePreviewCompilation(
  identifier,
  operation,
  waitTime = PREVIEW_DELAY,
) {
  queue.schedule(`preview-${identifier}`, waitTime, () =>
    sendThemeOperation(operation, { record: true }),
  );
}

/**
 * Compile a preview now (after the requests already queued).
 *
 * @param {Record<string, any>} operation
 * @returns {Promise<any>} The answer, or ``undefined`` if it failed.
 */
export async function compileThemePreview(operation) {
  const result = await queue.enqueue(() =>
    sendThemeOperation(operation, { record: true }),
  );
  return result.ok ? result.value : undefined;
}

/**
 * Preview the working copy on another page: a page id, or ``"sample"`` for
 * the sample page with every component. Unsaved changes are kept.
 *
 * @param {string} page
 * @returns {Promise<boolean>} Whether the preview was shown.
 */
export async function showPreviewPage(page) {
  const result = await queue.enqueue(() =>
    sendThemeOperation({ section: "preview", page }, { record: false }),
  );
  if (!result.ok || typeof result.value?.html !== "string") {
    return false;
  }
  renderCanvas(result.value.html, result.value.css);
  return true;
}

/* --------------------------------------------------------------------------
 * Persistence
 * -------------------------------------------------------------------------- */

/**
 * Send waiting previews, then save the working copy.
 *
 * @returns {Promise<boolean>} Whether the theme was saved.
 */
export async function saveTheme() {
  if (!hasUnsavedChanges()) {
    return true;
  }
  queue.flushScheduled();
  const result = await queue.enqueue(async () => {
    saved.saving = true;
    refreshThemeSaving();
    try {
      const data = await sendThemeOperation(
        { section: "save", id: themeId },
        { record: false },
      );
      saved.theme = snapshot(data.theme);
    } finally {
      saved.saving = false;
    }
  });
  refreshThemeSaving();
  return result.ok;
}
