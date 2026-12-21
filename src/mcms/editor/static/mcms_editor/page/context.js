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

/**
 * Read a JSON script element, or return ``fallback`` if the page has none.
 *
 * @template T
 * @param {string} id
 * @param {T} fallback
 * @returns {T}
 */
function readOptional(id, fallback) {
  const element = document.getElementById(id);
  return element
    ? (JSON.parse(element.textContent ?? "null") ?? fallback)
    : fallback;
}

/**
 * The site's shared sections, for the Shared section element (none in the
 * section editor: a section cannot hold another).
 *
 * @type {{identifier: string, name: string, published: boolean, edit_url: string}[]}
 */
export const sections = readOptional("mcms-editor-sections", []);

/**
 * The site's menus, for the Menu element.
 *
 * @type {{identifier: string, name: string, edit_url: string}[]}
 */
export const menus = readOptional("mcms-editor-menus", []);

/**
 * The theme's breakpoints, smallest first, for responsive styles.
 *
 * @type {{identifier: string, query: string}[]}
 */
export const breakpoints = readOptional("mcms-editor-breakpoints", []);

/**
 * The states (pseudo-classes) a style may have, in the order to offer them.
 *
 * @type {string[]}
 */
export const styleStates = readOptional("mcms-editor-style-states", [
  "hover",
  "focus",
  "focus-visible",
  "active",
]);

/**
 * The page's path (``/dests/<title>/``): its parameters are offered as data
 * (``--url.title--``). Empty in the layout editor.
 *
 * @type {string}
 */
/**
 * The site theme's animations and effects, and the animation triggers
 * (``[value, label]``), for an element's Animation and Effects sections.
 *
 * @type {{animations: string[], effects: string[], triggers: [string, string][]}}
 */
export const motionOptions = readOptional("mcms-editor-motion", {
  animations: [],
  effects: [],
  triggers: [],
});

export const pagePath = readOptional("mcms-editor-page-path", "");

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
