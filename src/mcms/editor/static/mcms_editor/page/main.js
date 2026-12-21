// @ts-check
/**
 * Entry point of the page editor: wires the panels together and starts the editor.
 *
 * @module
 */

import {
  iframe,
  initializeCanvas,
  renderCanvas,
  restoreCanvasSelection,
  setViewport,
} from "./canvas.js";
import { setupPreviewAs } from "./access.js";
import { renderComponentPanel } from "./components.js";
import {
  childrenMapping,
  componentRegister,
  dataMapping,
  html,
  layoutOptions,
  nodes,
  pagePath,
  parentMapping,
  published,
  rootNode,
  selectedLayout,
  templates,
  treeOperationUrl,
} from "./context.js";
import { bindShortcutHelp, showShortcutHelp } from "../shared/help.js";
import { bindShortcuts } from "../shared/shortcuts.js";
import { startInlineEdit } from "./inline.js";
import {
  copyNode,
  deleteNode,
  duplicateNode,
  moveNodeDown,
  moveNodeUp,
  pasteNode,
  publishNow,
  redo,
  saveNow,
  undo,
  updatePasteButton,
} from "./operations.js";
import { redoButton, undoButton } from "./saving.js";
import { selectNodeById } from "./selection.js";
import { state } from "./state.js";
import { initializeTabs } from "./tabs.js";
import { renderTree } from "./tree.js";

window.MCMS_EDITOR = {
  nodes: nodes,
  componentRegister: componentRegister,
  templates: templates,
  childrenMapping: childrenMapping,
  parentMapping: parentMapping,
  rootNode: rootNode,
  published: published,
  treeOperationUrl: treeOperationUrl,
  dataMapping: dataMapping,
  selectedLayout: selectedLayout,
  pagePath: pagePath,
};

export const layoutSelector = document.getElementById("layout-selector");

if (layoutSelector) {
  layoutOptions.forEach((layoutOption) => {
    const option = document.createElement("option");
    option.value = layoutOption;
    option.textContent = layoutOption;
    layoutSelector.appendChild(option);
  });
  // After the options exist (before C56 the value was set first, so the
  // selector showed "None" for a page with a layout).
  /** @type {HTMLSelectElement} */ (layoutSelector).value =
    selectedLayout ?? "";

  layoutSelector.addEventListener("change", (event) => {
    // "" is "None"; the server stores null.
    window.MCMS_EDITOR.selectedLayout =
      /** @type {HTMLSelectElement} */ (event.target).value || null;
    // Save at once: the answer redraws the canvas inside the new layout.
    void saveNow();
  });
}

export const viewportButtons = document.querySelectorAll("[data-viewport]");

viewportButtons.forEach((button) => {
  button.addEventListener("click", () => {
    setViewport(/** @type {HTMLElement} */ (button).dataset.viewport);
  });
});

export const saveButton = document.getElementById("action-save");

export const publishButton = document.getElementById("action-publish");

// The layout editor has no Publish button: layouts have no drafts.
if (publishButton) {
  // Shown only when the draft differs from the published page.
  publishButton.hidden = Boolean(window.MCMS_EDITOR.published);
  publishButton.addEventListener("click", () => {
    publishNow();
  });
}

saveButton.addEventListener("click", () => {
  saveNow();
});

undoButton?.addEventListener("click", undo);
redoButton?.addEventListener("click", redo);

export const pasteButton = document.getElementById("action-paste");
pasteButton?.addEventListener("click", () => {
  pasteNode();
});
// Something may be copied in another tab.
window.addEventListener("storage", updatePasteButton);
window.addEventListener("focus", updatePasteButton);

/** Select the parent of the selected node (Escape). */
function selectParent() {
  const selectedId = state.selectedNode?.id;
  const parentId = selectedId
    ? window.MCMS_EDITOR.parentMapping[selectedId]
    : null;
  if (parentId) {
    selectNodeById(parentId);
  }
}

/** Delete the selected node (not the root). */
function deleteSelected() {
  const selectedId = state.selectedNode?.id;
  if (selectedId && selectedId !== window.MCMS_EDITOR.rootNode) {
    deleteNode(selectedId);
  }
}

/** What the keyboard shortcuts do (see ``core/keys.js``). */
const shortcuts = {
  undo,
  redo,
  save: () => void saveNow(),
  copy: () => void copyNode(state.selectedNode?.id),
  paste: () => void pasteNode(),
  duplicate: () => void duplicateNode(state.selectedNode?.id),
  delete: deleteSelected,
  "select-parent": selectParent,
  "move-up": () => state.selectedNode && moveNodeUp(state.selectedNode.id),
  "move-down": () => state.selectedNode && moveNodeDown(state.selectedNode.id),
  "edit-text": () => void startInlineEdit(state.selectedNode?.id),
  help: () => showShortcutHelp(),
};

bindShortcuts(document, shortcuts);
bindShortcutHelp();

/**
 * After the canvas document loads: listen for shortcuts in it, and show the
 * selection (or select a node that was just added).
 */
function afterCanvasLoad() {
  if (!state.canvasDocument) {
    return;
  }
  bindShortcuts(state.canvasDocument, shortcuts);
  restoreCanvasSelection();
}

// Initialization Functions
setViewport("desktop");

initializeTabs();

renderComponentPanel();

renderTree();

renderCanvas(html);
// Registers its own listener for the canvas loading.
setupPreviewAs();

iframe.addEventListener("load", () => {
  initializeCanvas();
  afterCanvasLoad();
});

updatePasteButton();
