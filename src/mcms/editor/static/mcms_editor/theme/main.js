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
  previewUrl,
  saveButton,
  saveUrl,
  theme,
  themeId,
} from "./context.js";
import { bindShortcutHelp, showShortcutHelp } from "../shared/help.js";
import { bindShortcuts } from "../shared/shortcuts.js";
import { redoButton, refreshThemeSaving, undoButton } from "./dirty.js";
import { redoTheme, undoTheme } from "./history.js";
import { saveTheme } from "./preview.js";
import { state } from "./state.js";
import { renderThemeTree } from "./tree.js";

export const searchButton = document.getElementById("theme-search");

export const viewportButtons = document.querySelectorAll("[data-viewport]");

window.MCMS_THEME_EDITOR = {
  theme,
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
