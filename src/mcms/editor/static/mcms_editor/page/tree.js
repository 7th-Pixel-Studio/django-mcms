// @ts-check
/**
 * The render tree panel (behaviour unchanged in M5).
 *
 * @module
 */

import { nodeLabel } from "../core/tree.js";
import { componentRegister } from "./context.js";
import {
  handleDragEnd,
  handleDragLeave,
  handleDragOver,
  handleDragStart,
  handleDrop,
} from "./drag.js";
import {
  copyNode,
  deleteNode,
  duplicateNode,
  moveNodeDown,
  moveNodeUp,
} from "./operations.js";
import { selectNodeById } from "./selection.js";
import { state } from "./state.js";

export function renderTree() {
  const container = document.querySelector(".render-tree");

  if (!container) {
    return;
  }

  container.innerHTML = "";
  container.appendChild(renderTreeNode(window.MCMS_EDITOR.rootNode, 0, 1));
  updateTreeSelection();
}

export function renderTreeNode(nodeId, nodeIndex, childrenMax) {
  const node = window.MCMS_EDITOR.nodes[nodeId];

  if (!node) {
    return document.createDocumentFragment();
  }

  const wrapper = document.createElement("div");
  wrapper.className = "render-tree-node";
  wrapper.dataset.nodeId = nodeId;

  const row = document.createElement("div");
  row.className = "render-tree-node-row";

  // Make row Draggable
  if (nodeId !== window.MCMS_EDITOR.rootNode) {
    row.draggable = true;
    row.dataset.nodeId = nodeId;
    row.addEventListener("dragstart", handleDragStart);
    row.addEventListener("dragend", handleDragEnd);
  }
  row.addEventListener("dragover", handleDragOver);
  row.addEventListener("drop", handleDrop);
  row.addEventListener("dragleave", handleDragLeave);

  const label = document.createElement("button");
  label.type = "button";
  label.className = "render-tree-node-label";
  label.textContent = getNodeLabel(node);

  label.addEventListener("click", () => {
    selectNodeById(nodeId);
  });

  row.appendChild(label);

  row.appendChild(createTreeControls(nodeId, nodeIndex, childrenMax));

  wrapper.appendChild(row);

  const children = window.MCMS_EDITOR.childrenMapping[nodeId] ?? [];

  if (children.length) {
    // Add dropdown Button
    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "render-tree-toggle";
    toggle.textContent = children.length ? "▾" : "";
    toggle.disabled = !children.length;

    toggle.addEventListener("click", (event) => {
      event.stopPropagation();

      const childrenContainer = wrapper.querySelector(
        ":scope > .render-tree-children",
      );

      if (!childrenContainer) {
        return;
      }

      const collapsed = /** @type {HTMLElement} */ (childrenContainer).hidden;

      /** @type {HTMLElement} */ (childrenContainer).hidden = !collapsed;
      toggle.textContent = collapsed ? "▾" : "▸";
    });

    row.prepend(toggle);

    const childrenContainer = document.createElement("div");
    childrenContainer.className = "render-tree-children";
    let index = 0;

    children.forEach((childId) => {
      childrenContainer.appendChild(
        renderTreeNode(childId, index, children.length),
      );
      index = index + 1;
    });

    wrapper.appendChild(childrenContainer);
  }

  return wrapper;
}

export function getNodeLabel(node) {
  return nodeLabel(
    node,
    componentRegister[node.component_id],
    node.id == window.MCMS_EDITOR.rootNode,
  );
}

export function createTreeControls(nodeId, nodeIndex, childrenMax) {
  const controls = document.createElement("div");
  controls.className = "render-tree-node-controls";
  if (nodeId == window.MCMS_EDITOR.rootNode) {
    return controls;
  }

  const moveUp = document.createElement("button");
  moveUp.type = "button";
  moveUp.textContent = "↑";
  moveUp.title = "Move up";

  const moveDown = document.createElement("button");
  moveDown.type = "button";
  moveDown.textContent = "↓";
  moveDown.title = "Move down";
  if (nodeIndex == childrenMax - 1 || childrenMax <= 1) {
    moveDown.disabled = true;
    moveDown.classList.add("disabled");
  } else {
    moveDown.disabled = false;
    moveDown.classList.remove("disabled");
  }

  const remove = document.createElement("button");
  remove.type = "button";
  remove.textContent = "×";
  remove.title = "Delete";

  const duplicate = document.createElement("button");
  duplicate.type = "button";
  duplicate.textContent = "⧉";
  duplicate.title = "Duplicate (Ctrl+D)";

  const copy = document.createElement("button");
  copy.type = "button";
  copy.textContent = "⎘";
  copy.title = "Copy (Ctrl+C)";

  for (const button of [moveUp, moveDown, duplicate, copy, remove]) {
    button.setAttribute("aria-label", button.title.replace(/ \(.*\)$/, ""));
  }

  duplicate.addEventListener("click", (event) => {
    event.stopPropagation();
    duplicateNode(nodeId);
  });

  copy.addEventListener("click", (event) => {
    event.stopPropagation();
    void copyNode(nodeId);
  });

  moveUp.addEventListener("click", (event) => {
    event.stopPropagation();
    if (nodeIndex == 0) {
      return;
    }
    moveNodeUp(nodeId);
  });

  moveDown.addEventListener("click", (event) => {
    event.stopPropagation();
    if (nodeIndex == childrenMax - 1 || childrenMax <= 1) {
      return;
    }
    moveNodeDown(nodeId);
  });

  remove.addEventListener("click", (event) => {
    event.stopPropagation();
    deleteNode(nodeId);
  });

  controls.append(moveUp, moveDown, duplicate, copy, remove);

  return controls;
}

export function updateTreeSelection() {
  document.querySelectorAll(".render-tree-node").forEach((item) => {
    item.classList.toggle(
      "is-selected",
      /** @type {HTMLElement} */ (item).dataset.nodeId ===
        state.selectedNode?.id,
    );
  });
}

export function focusTreeNode(nodeId) {
  let parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  while (parentId) {
    expandTreeNode(parentId);
    parentId = window.MCMS_EDITOR.parentMapping[parentId];
  }

  const element = document.querySelector(
    `.render-tree-node-row[data-node-id="${nodeId}"]`,
  );

  const panel = document.querySelector(".editor-tree-panel");

  if (!element || !panel) {
    return;
  }

  const elementRect = element.getBoundingClientRect();
  const panelRect = panel.getBoundingClientRect();

  const isVisible =
    elementRect.top >= panelRect.top && elementRect.bottom <= panelRect.bottom;

  if (!isVisible) {
    element.scrollIntoView({
      behavior: "smooth",
      block: "center",
    });
  }
}

export function expandTreeNode(nodeId) {
  const row = document.querySelector(
    `.render-tree-node-row[data-node-id="${nodeId}"]`,
  );

  if (!row) {
    return;
  }

  const wrapper = row.parentElement;

  if (!wrapper) {
    return;
  }

  const childrenContainer = wrapper.querySelector(
    ":scope > .render-tree-children",
  );

  if (!childrenContainer) {
    return;
  }

  const toggle = row.querySelector(".render-tree-toggle");

  /** @type {HTMLElement} */ (childrenContainer).hidden = false;

  if (toggle) {
    toggle.textContent = "▾";
  }
}
