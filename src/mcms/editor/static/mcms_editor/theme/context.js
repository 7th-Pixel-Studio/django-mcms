// @ts-check
/**
 * Data the theme editor starts with, read from the page.
 *
 * @module
 */

export const saveButton = document.getElementById("action-save");

export const theme = JSON.parse(
  document.getElementById("mcms-theme").textContent,
);

export const html = JSON.parse(
  document.getElementById("mcms-editor-html").textContent,
);

export const initialThemeCSS = JSON.parse(
  document.getElementById("mcms-editor-theme").textContent,
);

/**
 * The editor's working copy of the theme: the one the server last returned
 * (``window.MCMS_THEME_EDITOR.theme``), or the one the page started with.
 *
 * Read it, never change it in place (C75): it is what the next request
 * sends, so a value typed into it before the server checked it was sent
 * with every later request and made each of them fail. Changes go to the
 * server as operations; the answer becomes the new working copy.
 *
 * @returns {any}
 */
export function currentTheme() {
  return window.MCMS_THEME_EDITOR?.theme ?? theme;
}

export const themeId = JSON.parse(
  document.getElementById("mcms-theme-id").textContent,
);

/**
 * Read an optional ``json_script`` value.
 *
 * @param {string} id
 * @param {any} fallback
 */
function readOptional(id, fallback) {
  const element = document.getElementById(id);
  return element
    ? (JSON.parse(element.textContent ?? "null") ?? fallback)
    : fallback;
}

/**
 * The pages the theme can be previewed on (sites the user may edit).
 *
 * @type {{id: string, label: string}[]}
 */
export const previewPages = readOptional("mcms-theme-preview-pages", []);

/**
 * The states (pseudo-classes) a style or effect may have, in order.
 *
 * @type {string[]}
 */
export const styleStates = readOptional("mcms-editor-style-states", [
  "hover",
  "focus",
  "focus-visible",
  "active",
]);

/** The page previewed first: a page id, or ``"sample"``. */
export const previewPage = readOptional("mcms-theme-preview-page", "sample");

export const csrfToken = /** @type {HTMLInputElement} */ (
  document.querySelector("[name=csrfmiddlewaretoken]")
).value;

export const previewUrlElement = document.getElementById("mcms-theme-preview");

export const saveUrlElement = document.getElementById("mcms-theme-save");

export const previewUrl = previewUrlElement
  ? JSON.parse(previewUrlElement.textContent)
  : window.MCMS_THEME_EDITOR?.previewUrl;

export const saveUrl = saveUrlElement
  ? JSON.parse(saveUrlElement.textContent)
  : window.MCMS_THEME_EDITOR?.saveUrl;
