// @ts-check
/**
 * Selecting nodes, from the canvas or the tree.
 *
 * @module
 */

import { findNode } from "../core/tree.js";
import { renderBreadcrumbs } from "./breadcrumbs.js";
import { focusCanvasNode, getCanvasNode } from "./canvas.js";
import { displayNodeProperties } from "./properties.js";
import { state } from "./state.js";
import { activateTab } from "./tabs.js";
import { focusTreeNode, updateTreeSelection } from "./tree.js";

export { findNode };

export function selectNode(element, nodeId) {
  if (!state.canvasDocument) {
    return;
  }

  state.canvasDocument
    .querySelectorAll(".mcms-editor-selected")
    .forEach((node) => {
      node.classList.remove("mcms-editor-selected");
    });

  if (element) {
    element.classList.add("mcms-editor-selected");
  }

  const node = findNode(window.MCMS_EDITOR.nodes, nodeId);

  if (!node) {
    console.warn("RenderNode not found:", nodeId);
    return;
  }

  state.selectedNode = node;
  state.selectedNodeType = node.component_id;

  if (nodeId !== window.MCMS_EDITOR.rootNode) {
    activateTab("properties");
  }
  displayNodeProperties(node);

  updateTreeSelection();
  renderBreadcrumbs(nodeId);
  if (element) {
    focusCanvasNode(nodeId);
  }
  focusTreeNode(nodeId);
}

export function selectNodeById(nodeId) {
  const node = window.MCMS_EDITOR.nodes[nodeId];

  if (!node) {
    return;
  }

  const element = getCanvasNode(nodeId);

  if (!element && nodeId !== window.MCMS_EDITOR.rootNode) {
    return;
  }

  selectNode(element, nodeId);
}
