// @ts-check
/**
 * Data the page editor starts with, read from the page (``json_script`` elements).
 *
 * @module
 */

export const nonEditableComponents = ["empty"];

export const pageId = JSON.parse(
  document.getElementById("mcms-page-id").textContent,
);

export const nodes = JSON.parse(
  document.getElementById("mcms-editor-nodes").textContent,
);

export const dataContextTypes = JSON.parse(
  document.getElementById("mcms-data-context-types").textContent,
);

export const published = JSON.parse(
  document.getElementById("mcms-editor-published").textContent,
);

export const componentRegister = JSON.parse(
  document.getElementById("mcms-editor-components").textContent,
);

export const childrenMapping = JSON.parse(
  document.getElementById("mcms-editor-children-mapping").textContent,
);

export const parentMapping = JSON.parse(
  document.getElementById("mcms-editor-parent-mapping").textContent,
);

export const rootNode = JSON.parse(
  document.getElementById("mcms-editor-root-node").textContent,
);

export const treeOperationUrl = JSON.parse(
  document.getElementById("mcms-editor-tree-operation").textContent,
);

export const dataMapping = JSON.parse(
  document.getElementById("mcms-editor-data-mapping").textContent,
);

export const templates = JSON.parse(
  document.getElementById("mcms-editor-templates").textContent,
);

export const layoutOptions = JSON.parse(
  document.getElementById("mcms-layout-options").textContent,
);

export const selectedLayout = JSON.parse(
  document.getElementById("mcms-selected-layout").textContent,
);

export const csrfToken = /** @type {HTMLInputElement} */ (
  document.querySelector("[name=csrfmiddlewaretoken]")
).value;

export const html = JSON.parse(
  document.getElementById("mcms-editor-html").textContent,
);

/** The tree in its stored form (for undo and copy); see ``core/tree.js``. */
export const storedTree = JSON.parse(
  document.getElementById("mcms-editor-tree")?.textContent ?? "null",
);
