// @ts-check
/**
 * Mutable state of the page editor: the selected node and drag state.
 *
 * @module
 */

/** Mutable editor state shared by the modules. */
export const state = {
  selectedNode: /** @type {any} */ (null),
  selectedNodeType: /** @type {any} */ (null),
  activeTab: /** @type {any} */ ("properties"),
  draggedNodeId: /** @type {any} */ (null),
  dropTarget: /** @type {any} */ (null),
  canvasDocument: /** @type {any} */ (null),
  /** A node to select once the canvas has loaded (e.g. one just added). */
  pendingSelection: /** @type {string | null} */ (null),
  /** The text being edited on the canvas (see inline.js), or ``null``. */
  inlineEditing:
    /** @type {{nodeId: string, field: string, original: string} | null} */ (
      null
    ),
  /** A rendering that arrived while text was being edited. */
  deferredCanvasHtml: /** @type {string | null} */ (null),
};
