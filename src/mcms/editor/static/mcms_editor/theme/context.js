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

export const themeId = JSON.parse(
  document.getElementById("mcms-theme-id").textContent,
);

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
