// @ts-check
/**
 * Drag and drop in the render tree.
 *
 * @module
 */

import { isDescendant as isDescendantIn } from "../core/tree.js";
import { performTreeOperation, recordChange } from "./operations.js";
import { tracked } from "./saving.js";
import { state } from "./state.js";

export function handleDragStart(event) {
  state.draggedNodeId = event.currentTarget.dataset.nodeId;

  event.dataTransfer.effectAllowed = "move";
  event.dataTransfer.setData("text/plain", state.draggedNodeId);

  event.currentTarget.classList.add("is-dragging");
}

export function handleDragOver(event) {
  event.preventDefault();

  if (!state.draggedNodeId) {
    return;
  }

  const targetRow = event.currentTarget;
  const targetNodeId = targetRow.dataset.nodeId;

  if (!targetNodeId) {
    return;
  }

  // Cannot drop onto itself.
  if (targetNodeId === state.draggedNodeId) {
    clearDropTarget();
    event.dataTransfer.dropEffect = "none";
    return;
  }

  // Cannot move a node into one of its descendants.
  if (isDescendant(state.draggedNodeId, targetNodeId)) {
    clearDropTarget();
    event.dataTransfer.dropEffect = "none";
    return;
  }

  const targetNode = window.MCMS_EDITOR.nodes[targetNodeId];

  if (!targetNode) {
    return;
  }

  let position = getDropPosition(event, targetRow);

  // The root can only be a parent.
  if (targetNodeId === window.MCMS_EDITOR.rootNode) {
    position = "inside";
  }

  setDropTarget(targetRow, targetNodeId, position);

  event.dataTransfer.dropEffect = "move";
}

export function handleDrop(event) {
  event.preventDefault();

  if (!state.draggedNodeId) {
    return;
  }

  const targetRow = event.currentTarget;
  const targetNodeId = targetRow.dataset.nodeId;

  if (!targetNodeId) {
    return;
  }

  if (targetNodeId === state.draggedNodeId) {
    return;
  }

  if (isDescendant(state.draggedNodeId, targetNodeId)) {
    return;
  }

  const position = getDropPosition(event, targetRow);

  state.dropTarget = {
    nodeId: targetNodeId,
    position:
      targetNodeId === window.MCMS_EDITOR.rootNode ? "inside" : position,
  };

  performDropOperation();
}

export function handleDragLeave(event) {
  const row = event.currentTarget;

  // Ignore dragleave events caused by moving between
  // children inside the row.
  if (row.contains(event.relatedTarget)) {
    return;
  }

  if (state.dropTarget?.nodeId === row.dataset.nodeId) {
    clearDropTarget();
  }
}

export async function performDropOperation() {
  if (!state.draggedNodeId || !state.dropTarget) {
    return;
  }

  const sourceNodeId = state.draggedNodeId;
  const targetNodeId = state.dropTarget.nodeId;
  const position = state.dropTarget.position;

  const sourceParentId = window.MCMS_EDITOR.parentMapping[sourceNodeId] ?? null;

  const targetParentId = window.MCMS_EDITOR.parentMapping[targetNodeId] ?? null;

  try {
    if (position === "inside") {
      await performTreeOperation({
        operation: "move",
        nodeId: sourceNodeId,
        newParentId: targetNodeId,
      });

      return;
    }

    /*
     * BEFORE / AFTER
     *
     * The target's parent becomes the new parent of the dragged node.
     *
     * If the source already has the same parent, we only need reorder().
     */
    if (sourceParentId === targetParentId) {
      const siblings = window.MCMS_EDITOR.childrenMapping[targetParentId] ?? [];

      const sourceIndex = siblings.indexOf(sourceNodeId);
      const targetIndex = siblings.indexOf(targetNodeId);

      if (sourceIndex === -1 || targetIndex === -1) {
        return;
      }

      let newIndex;

      if (position === "before") {
        newIndex = targetIndex;

        // Removing the source shifts the target one position left.
        if (sourceIndex < targetIndex) {
          newIndex -= 1;
        }
      } else {
        // AFTER
        newIndex = targetIndex + 1;

        if (sourceIndex < targetIndex) {
          newIndex -= 1;
        }
      }

      await performTreeOperation({
        operation: "reorder",
        nodeId: sourceNodeId,
        index: newIndex,
      });

      return;
    }

    /*
     * Different parents.
     *
     * move() changes the parent first. After the server responds,
     * the node is now part of the target parent's children.
     *
     * We can then reorder it into the desired position.
     */
    // Two operations, one step for undo.
    const before = tracked.tree;
    const result = await performTreeOperation(
      {
        operation: "move",
        nodeId: sourceNodeId,
        newParentId: targetParentId,
      },
      { record: false },
    );

    if (!result) {
      return;
    }

    const siblings = window.MCMS_EDITOR.childrenMapping[targetParentId] ?? [];

    const targetIndex = siblings.indexOf(targetNodeId);

    if (targetIndex === -1) {
      recordChange(before);
      return;
    }

    let newIndex = position === "before" ? targetIndex : targetIndex + 1;

    await performTreeOperation(
      {
        operation: "reorder",
        nodeId: sourceNodeId,
        index: newIndex,
      },
      { record: false },
    );
    recordChange(before);
  } finally {
    clearDragState();
  }
}

export function handleDragEnd(event) {
  clearDragState();
}

export function setDropTarget(element, nodeId, position) {
  clearDropTarget();

  state.dropTarget = {
    nodeId,
    position,
  };

  if (position === "before") {
    element.classList.add("is-drop-before");
  } else if (position === "after") {
    element.classList.add("is-drop-after");
  } else {
    element.classList.add("is-drop-inside");
  }
}

export function clearDropTarget() {
  document
    .querySelectorAll(
      ".render-tree-node-row.is-drop-before, " +
        ".render-tree-node-row.is-drop-after, " +
        ".render-tree-node-row.is-drop-inside",
    )
    .forEach((element) => {
      element.classList.remove(
        "is-drop-before",
        "is-drop-after",
        "is-drop-inside",
      );
    });

  state.dropTarget = null;
}

export function clearDragState() {
  document
    .querySelectorAll(".render-tree-node-row.is-dragging")
    .forEach((element) => {
      element.classList.remove("is-dragging");
    });

  clearDropTarget();

  state.draggedNodeId = null;
}

export function getDropPosition(event, element) {
  const rect = element.getBoundingClientRect();
  const y = event.clientY - rect.top;
  const ratio = y / rect.height;

  if (ratio < 0.25) {
    return "before";
  }

  if (ratio > 0.75) {
    return "after";
  }

  return "inside";
}

export function isDescendant(draggedNodeId, targetNodeId) {
  return isDescendantIn(
    window.MCMS_EDITOR.childrenMapping,
    draggedNodeId,
    targetNodeId,
  );
}
