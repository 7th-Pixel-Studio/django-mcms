// @ts-check
/**
 * Entry point of the theme editor.
 *
 * @module
 */

import {
  iframe,
  initializeCanvas,
  renderCanvas,
  setViewport,
} from "./canvas.js";
import {
  html,
  initialThemeCSS,
  previewPage,
  previewPages,
  previewUrl,
  saveButton,
  saveUrl,
  theme,
  themeId,
} from "./context.js";
import { themeFile } from "../core/theme_file.js";
import { bindShortcutHelp, showShortcutHelp } from "../shared/help.js";
import { bindShortcuts } from "../shared/shortcuts.js";
import { redoButton, refreshThemeSaving, undoButton } from "./dirty.js";
import { redoTheme, undoTheme } from "./history.js";
import { saveTheme, showPreviewPage } from "./preview.js";
import { state } from "./state.js";
import { renderThemeTree } from "./tree.js";

export const searchButton = document.getElementById("theme-search");

export const viewportButtons = document.querySelectorAll("[data-viewport]");

window.MCMS_THEME_EDITOR = {
  // A copy: the page's data stays the starting point (saved state).
  theme: structuredClone(theme),
  selectedItem: null,
  isDirty: false,
  previewUrl,
  saveUrl,
  themeId,
};

/* --------------------------------------------------------------------------
 * Initialization
 * -------------------------------------------------------------------------- */

setViewport("desktop");

renderThemeTree();

renderCanvas(html, initialThemeCSS);

initializeCanvas();

/* The page the theme is previewed on: the sample page or a site page. */
const previewSelect = /** @type {HTMLSelectElement | null} */ (
  document.getElementById("theme-preview-page")
);
if (previewSelect) {
  for (const page of previewPages) {
    previewSelect.appendChild(new Option(page.label, page.id));
  }
  previewSelect.value = previewPage;
  if (previewSelect.value !== previewPage) {
    previewSelect.value = "sample";
  }
  previewSelect.addEventListener("change", async () => {
    previewSelect.disabled = true;
    try {
      if (await showPreviewPage(previewSelect.value)) {
        // A reload keeps the chosen page.
        const url = new URL(window.location.href);
        url.searchParams.set("page", previewSelect.value);
        window.history.replaceState(null, "", url);
      }
    } finally {
      previewSelect.disabled = false;
    }
  });
}

/* Export: the working copy, unsaved changes included, as a file. */
document.getElementById("action-export")?.addEventListener("click", () => {
  const file = themeFile(window.MCMS_THEME_EDITOR.theme);
  const link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob([file.text], { type: "application/json" }),
  );
  link.download = file.name;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});

if (saveButton) {
  // saveButton.disabled = true;
  saveButton.addEventListener("click", () => void saveTheme());
}

if (searchButton) {
  searchButton.addEventListener("input", (e) => {
    const searchTerm = /** @type {HTMLInputElement} */ (
      e.target
    ).value.toLowerCase();
    const items = document.querySelectorAll(".render-tree-node");
    items.forEach((item) => {
      if (
        /** @type {HTMLElement} */ (item).dataset.identifier &&
        !(
          /** @type {HTMLElement} */ (item).dataset.identifier
            ?.toLowerCase()
            .includes(searchTerm)
        )
      ) {
        /** @type {HTMLElement} */ (item).style.display = "none";
      } else {
        /** @type {HTMLElement} */ (item).style.display = "block";
      }
    });
  });
}

viewportButtons.forEach((button) => {
  button.addEventListener("click", () => {
    setViewport(/** @type {HTMLElement} */ (button).dataset.viewport);
  });
});

/* --------------------------------------------------------------------------
 * Undo, redo and shortcuts (the leave warning is in dirty.js)
 * -------------------------------------------------------------------------- */

undoButton?.addEventListener("click", undoTheme);
redoButton?.addEventListener("click", redoTheme);

const shortcuts = {
  undo: undoTheme,
  redo: redoTheme,
  save: () => void saveTheme(),
  help: showShortcutHelp,
};

bindShortcuts(document, shortcuts);
bindShortcutHelp();

// Key presses in the preview frame do not reach this document.
iframe?.addEventListener("load", () => {
  if (state.canvasDocument) {
    bindShortcuts(state.canvasDocument, shortcuts);
  }
});

refreshThemeSaving();
