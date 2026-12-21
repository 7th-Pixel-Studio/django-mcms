// @ts-check
/**
 * Tree operations sent to the server, and applying its answer.
 *
 * Every operation goes through the save queue (``saving.js``), so requests
 * are sent one at a time, in order. Operations that change the tree are
 * recorded for undo.
 *
 * @module
 */

import { extractSubtree, pastePosition } from "../core/tree.js";
import { readClipboard, writeClipboard } from "../shared/clipboard.js";
import { renderBreadcrumbs } from "./breadcrumbs.js";
import { renderCanvas } from "./canvas.js";
import { csrfToken, pageId } from "./context.js";
import {
  flashStatus,
  queue,
  refreshSaving,
  tracked,
  undoHistory,
} from "./saving.js";
import { selectNode } from "./selection.js";
import { state } from "./state.js";
import { renderTree } from "./tree.js";

/** Operations that change the tree, and so can be undone. */
export const RECORDED_OPERATIONS = new Set([
  "add_child",
  "add_template",
  "update_node",
  "remove",
  "move",
  "reorder",
  "duplicate",
  "paste",
  "detach_section",
]);

/** How long field edits wait before they are sent (ms). */
export const EDIT_DELAY = 2000;

/**
 * @typedef {object} OperationOptions
 * @property {boolean} [record] Record the change for undo (default: true for
 *   the operations in ``RECORDED_OPERATIONS``). Steps of a change made of
 *   several operations pass ``false`` and record the whole with
 *   ``recordChange``.
 */

export function moveNodeUp(nodeId) {
  const parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  if (!parentId) {
    return;
  }

  const siblings = window.MCMS_EDITOR.childrenMapping[parentId] ?? [];
  const index = siblings.indexOf(nodeId);
  if (index <= 0) {
    return;
  }

  performTreeOperation({
    operation: "reorder",
    nodeId,
    index: index - 1,
  });
}

export function moveNodeDown(nodeId) {
  const parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  if (!parentId) {
    return;
  }

  const siblings = window.MCMS_EDITOR.childrenMapping[parentId] ?? [];
  const index = siblings.indexOf(nodeId);

  if (index === -1 || index >= siblings.length - 1) {
    return;
  }

  performTreeOperation({
    operation: "reorder",
    nodeId,
    index: index + 1,
  });
}

export function deleteNode(nodeId) {
  const parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  if (!parentId) {
    return;
  }

  performTreeOperation({
    operation: "remove",
    nodeId,
  });
  selectNode(null, window.MCMS_EDITOR.rootNode);
}

export function addNode(nodeId, componentId) {
  performTreeOperation({
    operation: "add_child",
    parentId: nodeId,
    componentId,
  });
}

export function addTemplate(nodeId, template) {
  performTreeOperation({
    operation: "add_template",
    parentId: nodeId,
    template,
  });
}

export function updateNode(
  nodeId,
  nodeValues,
  dataContext,
  style = null,
  immediate = false,
) {
  scheduleNodeUpdate(
    nodeId,
    nodeValues,
    dataContext,
    style,
    immediate ? 0 : EDIT_DELAY,
  );
}

/**
 * Apply a new editor state from the server.
 *
 * @param {any} data The server's answer.
 * @param {{fromPanel?: boolean}} [options] ``fromPanel``: the change was an
 *   edit of the selected node's fields (Properties panel or canvas text).
 *   The panel is then left alone, so typing in it is not interrupted.
 */
export function updateEditorState(data, options = {}) {
  const new_nodes = data.nodes;
  const selectedId = state.selectedNode?.id ?? null;

  if (options.fromPanel && selectedId && new_nodes[selectedId]) {
    // The panel's node object holds the newest values (typing may have gone
    // on while the request was out): keep it.
    new_nodes[selectedId] = state.selectedNode;
  }

  window.MCMS_EDITOR.nodes = new_nodes;
  window.MCMS_EDITOR.childrenMapping = data.children_mapping;
  window.MCMS_EDITOR.parentMapping = data.parent_mapping;
  window.MCMS_EDITOR.rootNode = data.root_node;
  window.MCMS_EDITOR.published = data.published;
  // Publish is offered only when there is something to publish.
  const publishButton = document.getElementById("action-publish");
  if (publishButton) {
    publishButton.hidden = Boolean(data.published);
  }
  window.MCMS_EDITOR.selectedLayout = data.selected_layout;

  renderTree();

  if (data.created_node && new_nodes[data.created_node]) {
    // Selected once the new rendering is on the canvas.
    state.pendingSelection = data.created_node;
    renderCanvas(data.html);
    return;
  }

  if (selectedId && !new_nodes[selectedId]) {
    // The selected node is gone (deleted, or undone): select the root.
    state.selectedNode = null;
    state.pendingSelection = data.root_node;
  } else if (selectedId && !options.fromPanel) {
    // Show the node's new values (after undo, a move…).
    state.pendingSelection = selectedId;
  }

  renderCanvas(data.html);
  renderBreadcrumbs(state.selectedNode?.id);
}

/**
 * Send one operation now (call it from a queue task) and apply the answer.
 *
 * @param {Record<string, any>} operation The request body.
 * @param {OperationOptions} [options]
 * @returns {Promise<any>} The new editor state.
 * @throws {Error} If the request failed or the server refused it.
 */
export async function sendTreeOperation(operation, options = {}) {
  // Read when sent, so a layout chosen while this waited is used.
  operation["layout"] = window.MCMS_EDITOR.selectedLayout;
  const record = options.record ?? RECORDED_OPERATIONS.has(operation.operation);

  /** @type {any} */
  let data;
  try {
    const response = await fetch(
      `${window.MCMS_EDITOR.treeOperationUrl}${pageId}/`,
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
      throw new Error(data.error || "Tree operation failed.");
    }
  } catch (error) {
    console.error("Tree operation failed:", error);
    throw error;
  }

  const before = tracked.tree;
  if (data.tree) {
    tracked.tree = JSON.stringify(data.tree);
  }
  if (record) {
    undoHistory.record(before, tracked.tree);
  }

  updateEditorState(data, {
    fromPanel:
      operation.operation === "update_node" &&
      operation.nodeId === state.selectedNode?.id,
  });

  return data;
}

/**
 * Queue an operation and wait for its answer.
 *
 * @param {Record<string, any>} operation The request body.
 * @param {OperationOptions} [options]
 * @returns {Promise<any>} The new editor state, or ``undefined`` if it failed
 *   (the status line shows why).
 */
export async function performTreeOperation(operation, options = {}) {
  const result = await queue.enqueue(() =>
    sendTreeOperation(operation, options),
  );
  return result.ok ? result.value : undefined;
}

/**
 * Record a change made of several operations (sent with ``record: false``)
 * as one step for undo.
 *
 * @param {string} before ``tracked.tree`` from before the first operation.
 */
export function recordChange(before) {
  undoHistory.record(before, tracked.tree);
}

/**
 * Wait ``waitTime`` ms, then send the node's values (a newer edit of the same
 * node replaces a waiting one).
 */
export function scheduleNodeUpdate(
  nodeId,
  nodeValues,
  dataContext,
  style,
  waitTime = EDIT_DELAY,
) {
  queue.schedule(`node-${nodeId}`, waitTime, () =>
    sendTreeOperation({
      operation: "update_node",
      nodeId,
      nodeValues,
      dataContext,
      style,
    }),
  );
}

/* --------------------------------------------------------------------------
 * Undo and redo
 * -------------------------------------------------------------------------- */

/**
 * Restore the undo (or redo) target through the server.
 *
 * @param {"undo" | "redo"} direction
 */
async function restore(direction) {
  const target =
    direction === "undo" ? undoHistory.undoTarget() : undoHistory.redoTarget();
  if (!target) {
    return;
  }
  const before = tracked.tree;
  await sendTreeOperation(
    { operation: "restore", tree: JSON.parse(target) },
    { record: false },
  );
  if (direction === "undo") {
    undoHistory.undone(before);
  } else {
    undoHistory.redone(before);
  }
}

/** Undo the last change (after sending any edits still waiting). */
export function undo() {
  queue.flushScheduled();
  void queue.enqueue(() => restore("undo"));
}

/** Redo the last undone change. */
export function redo() {
  queue.flushScheduled();
  void queue.enqueue(() => restore("redo"));
}

/* --------------------------------------------------------------------------
 * Saving and publishing
 * -------------------------------------------------------------------------- */

/** Send waiting edits, then save the draft. */
export function saveNow() {
  queue.flushScheduled();
  return performTreeOperation({ operation: "save" });
}

/** Send waiting edits, then publish. */
export function publishNow() {
  queue.flushScheduled();
  return performTreeOperation({ operation: "publish" });
}

/* --------------------------------------------------------------------------
 * Duplicate, copy and paste
 * -------------------------------------------------------------------------- */

/**
 * Put a copy of a node (and everything in it) right after it.
 *
 * @param {string} nodeId
 */
export function duplicateNode(nodeId) {
  if (!nodeId || nodeId === window.MCMS_EDITOR.rootNode) {
    return;
  }
  queue.flushScheduled();
  return performTreeOperation({ operation: "duplicate", nodeId });
}

/**
 * Replace a shared section element with a copy of the section's content,
 * which then belongs to this page and changes on its own.
 *
 * @param {string} nodeId
 */
export function detachSection(nodeId) {
  if (!nodeId) {
    return;
  }
  queue.flushScheduled();
  return performTreeOperation({ operation: "detach_section", nodeId });
}

/**
 * Copy a node (and everything in it) to the editor clipboard.
 *
 * Waiting edits are sent first, so the copy has them.
 *
 * @param {string} nodeId
 */
export async function copyNode(nodeId) {
  if (!nodeId || nodeId === window.MCMS_EDITOR.rootNode) {
    return;
  }
  await queue.flush();
  const branch = extractSubtree(JSON.parse(tracked.tree), nodeId);
  if (!branch) {
    return;
  }
  writeClipboard(branch);
  updatePasteButton();
  flashStatus("Copied");
}

/** Paste the copied branch after the selected node (or into the root). */
export function pasteNode() {
  const branch = readClipboard();
  if (!branch) {
    return;
  }
  const { parentId, index } = pastePosition(
    window.MCMS_EDITOR.childrenMapping,
    window.MCMS_EDITOR.parentMapping,
    window.MCMS_EDITOR.rootNode,
    state.selectedNode?.id,
  );
  queue.flushScheduled();
  return performTreeOperation({
    operation: "paste",
    parentId,
    index,
    tree: branch,
  });
}

/** Enable the paste button when something has been copied. */
export function updatePasteButton() {
  const button = document.getElementById("action-paste");
  if (button) {
    /** @type {HTMLButtonElement} */ (button).disabled = !readClipboard();
  }
  refreshSaving();
}
