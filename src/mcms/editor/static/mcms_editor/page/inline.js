// @ts-check
/**
 * Editing text directly on the canvas.
 *
 * Double-click an element (or select it and press Enter or F2) to edit its
 * text where it is. Typing updates the node like the Properties field does;
 * Enter (Ctrl/Cmd+Enter for long text) or leaving the element finishes, and
 * Escape puts the text back. Only plain text can be edited this way: see
 * ``inlineTextField`` in ``core/tree.js``.
 *
 * @module
 */

import { inlineTextField } from "../core/tree.js";
import { getCanvasNode, renderCanvas } from "./canvas.js";
import { scheduleNodeUpdate, updateNode } from "./operations.js";
import { selectNode } from "./selection.js";
import { state } from "./state.js";

/**
 * Start editing a node's text on the canvas, if it has plain text.
 *
 * @param {string | null | undefined} nodeId
 * @returns {boolean} Whether editing started.
 */
export function startInlineEdit(nodeId) {
  if (!nodeId || state.inlineEditing) {
    return false;
  }
  const node = window.MCMS_EDITOR.nodes[nodeId];
  const component = node
    ? window.MCMS_EDITOR.componentRegister[node.component_id]
    : undefined;
  const field = node
    ? inlineTextField(
        node,
        component,
        window.MCMS_EDITOR.nodes,
        window.MCMS_EDITOR.parentMapping,
      )
    : null;
  const element = /** @type {HTMLElement | null} */ (getCanvasNode(nodeId));
  // Elements with child elements (icons, nested markup) are not plain text.
  if (!field || !element || element.children.length > 0) {
    return false;
  }

  if (state.selectedNode?.id !== nodeId) {
    selectNode(element, nodeId);
  }
  // Keep the node the Properties panel edits, so both stay in step.
  const edited = state.selectedNode ?? node;

  state.inlineEditing = {
    nodeId,
    field,
    original: String(edited.values[field] ?? ""),
  };
  const multiline = component.fields[field].type === "long_text";

  try {
    element.contentEditable = "plaintext-only";
  } catch {
    // Browsers without plaintext-only: the text is read back as plain text.
    element.contentEditable = "true";
  }
  element.classList.add("mcms-editor-editing");
  element.setAttribute("spellcheck", "true");
  element.focus();
  selectContents(element);

  let changed = false;

  const onInput = () => {
    changed = true;
    edited.values[field] = element.innerText.replace(/\n$/, "");
    syncPropertiesField(field, edited.values[field]);
    scheduleNodeUpdate(
      nodeId,
      edited.values,
      edited.data_context,
      edited.style ?? null,
    );
  };

  /** @param {KeyboardEvent} event */
  const onKeyDown = (event) => {
    if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      finish(false);
    } else if (
      event.key === "Enter" &&
      (!multiline || event.ctrlKey || event.metaKey) &&
      !event.shiftKey
    ) {
      event.preventDefault();
      event.stopPropagation();
      finish(true);
    }
  };

  const onBlur = () => finish(true);

  /** @param {boolean} keep Keep the new text (otherwise put the old back). */
  const finish = (keep) => {
    if (!state.inlineEditing || state.inlineEditing.nodeId !== nodeId) {
      return;
    }
    const { original } = state.inlineEditing;
    state.inlineEditing = null;
    element.removeEventListener("input", onInput);
    element.removeEventListener("keydown", onKeyDown);
    element.removeEventListener("blur", onBlur);
    element.removeAttribute("contenteditable");
    element.removeAttribute("spellcheck");
    element.classList.remove("mcms-editor-editing");

    if (!keep) {
      element.textContent = original;
      edited.values[field] = original;
      syncPropertiesField(field, original);
    }
    if (changed) {
      // Send now; this replaces an edit still waiting to be sent.
      updateNode(
        nodeId,
        edited.values,
        edited.data_context,
        edited.style ?? null,
        true,
      );
    }

    const deferred = state.deferredCanvasHtml;
    state.deferredCanvasHtml = null;
    if (deferred !== null) {
      renderCanvas(deferred);
    }
  };

  element.addEventListener("input", onInput);
  element.addEventListener("keydown", onKeyDown);
  element.addEventListener("blur", onBlur);
  return true;
}

/**
 * Select all the text of an element being edited.
 *
 * @param {HTMLElement} element
 */
function selectContents(element) {
  const doc = element.ownerDocument;
  const selection = doc.getSelection();
  if (!selection) {
    return;
  }
  const range = doc.createRange();
  range.selectNodeContents(element);
  selection.removeAllRanges();
  selection.addRange(range);
}

/**
 * Show the new text in the Properties field of the same name.
 *
 * @param {string} field
 * @param {string} value
 */
function syncPropertiesField(field, value) {
  const input = /** @type {HTMLInputElement | null} */ (
    document.querySelector(
      `.properties-panel [data-field="${CSS.escape(field)}"]`,
    )
  );
  if (input && input.value !== value) {
    input.value = value;
  }
}
