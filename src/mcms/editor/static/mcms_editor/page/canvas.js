// @ts-check
/**
 * The canvas: the iframe that shows the page, viewports, and updating rendered nodes.
 *
 * The frame is written once; after that, each new rendering from the server
 * replaces the page's content inside the same document ("in place"), so the
 * scroll position, the frame's listeners and the theme CSS stay. While text
 * is edited on the canvas, a new rendering waits until the editing ends.
 *
 * @module
 */

import { resolveHtmlTag as resolveTag } from "../core/tree.js";
import { viewportButtons } from "./main.js";
import { updateNode } from "./operations.js";
import { startInlineEdit } from "./inline.js";
import { selectNode, selectNodeById } from "./selection.js";
import { state } from "./state.js";

export const iframe = document.getElementById("mcms-editor-canvas");

export const themeCSS = JSON.parse(
  document.getElementById("mcms-editor-theme").textContent,
);

export function setViewport(viewport) {
  const widths = {
    desktop: "100%",
    tablet: "768px",
    mobile: "375px",
  };

  const width = widths[viewport];

  if (!width) {
    return;
  }

  iframe.style.width = width;

  viewportButtons.forEach((button) => {
    button.classList.toggle(
      "is-active",
      /** @type {HTMLElement} */ (button).dataset.viewport === viewport,
    );
  });
}

/** Whether the canvas document is ready for in-place updates. */
function canvasReady() {
  return Boolean(state.canvasDocument?.querySelector(".canvas-iframe"));
}

/**
 * Show ``html`` (the server's rendering of the page) on the canvas.
 *
 * @param {string} html
 */
export function renderCanvas(html) {
  if (state.inlineEditing) {
    // Applied when the editing ends (see inline.js).
    state.deferredCanvasHtml = html;
    return;
  }
  if (canvasReady()) {
    const root = state.canvasDocument.querySelector(".canvas-iframe");
    if (root.innerHTML !== html) {
      root.innerHTML = html;
    }
    restoreCanvasSelection();
    return;
  }
  writeCanvasDocument(html);
}

/**
 * Show the selection again after the canvas content changed, or select a
 * node that was just added (``state.pendingSelection``).
 */
export function restoreCanvasSelection() {
  if (!canvasReady()) {
    return;
  }
  markLayoutElements();
  if (state.pendingSelection) {
    const nodeId = state.pendingSelection;
    state.pendingSelection = null;
    selectNodeById(nodeId);
    return;
  }
  const selectedId = state.selectedNode?.id;
  if (selectedId) {
    getCanvasNode(selectedId)?.classList.add("mcms-editor-selected");
  }
}

/**
 * Mark the elements that belong to the page's layout, not to the page.
 *
 * The canvas shows a page inside its layout (C56). The layout's elements are
 * not the page's nodes: they are edited in the layout editor, so here they
 * are not outlined or selectable.
 */
function markLayoutElements() {
  const nodes = window.MCMS_EDITOR.nodes;
  state.canvasDocument
    .querySelectorAll(".canvas-iframe [id]")
    .forEach((element) => {
      element.classList.toggle("mcms-editor-layout", !(element.id in nodes));
    });
}

/**
 * Return the page node's element at ``target``: the nearest element that
 * is a node of the page (layout elements around it are skipped).
 *
 * @param {Element} target
 * @returns {HTMLElement | null}
 */
function pageElementAt(target) {
  const nodes = window.MCMS_EDITOR.nodes;
  let element = target.closest("[id]");
  while (element && !(element.id in nodes)) {
    element = element.parentElement?.closest("[id]") ?? null;
  }
  return /** @type {HTMLElement | null} */ (element);
}

/**
 * Write the whole canvas document (the first time).
 *
 * @param {string} html
 */
function writeCanvasDocument(html) {
  const documentHTML = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <style>
            ${themeCSS}
        </style>
        <style>
        .canvas-iframe [id] {
          cursor: pointer !important;
        }

        .canvas-iframe [id]:hover {
          outline: 1px dashed #999;
          outline-offset: -1px;
        }

        .canvas-iframe [id].mcms-editor-selected {
          outline: 2px solid #2563eb;
          outline-offset: -2px;
        }

        /* The page's layout (edited in the layout editor). */
        .canvas-iframe .mcms-editor-layout {
          cursor: default !important;
        }

        .canvas-iframe .mcms-editor-layout:hover {
          outline: none;
        }

        /* A shared section: its content is edited in its own editor. */
        .canvas-iframe .shared_section {
          outline: 1px dashed #0d9488;
          outline-offset: 2px;
        }

        /* Elements with an access rule; hidden by "Preview as". */
        .canvas-iframe [data-mcms-access] {
          outline: 1px dashed #7c3aed;
          outline-offset: 2px;
        }

        .canvas-iframe .mcms-preview-hidden {
          display: none !important;
        }

        .canvas-iframe .mcms-editor-disabled {
          opacity: 0.6;
        }

        .canvas-iframe .mcms-editor-editing {
          cursor: text !important;
          outline: 2px solid #16a34a !important;
          outline-offset: 2px;
        }
      </style>
    </head>
    <body>
        <div class="root canvas-iframe">
            ${html}
        </div>
    </body>
    </html>
  `;

  /** @type {HTMLIFrameElement} */ (iframe).srcdoc = documentHTML;
}

export function resolveHtmlTag(node) {
  return resolveTag(
    node,
    window.MCMS_EDITOR.componentRegister[node.component_id],
  );
}

/**
 * Show a field change on the canvas at once, then send it (after the usual
 * wait, or at once with ``immediate``). The server's rendering replaces the
 * preview when it arrives.
 *
 * @param {any} node
 * @param {string} fieldName
 * @param {boolean} [immediate]
 */
export function updateCanvasNode(node, fieldName, immediate = false) {
  previewCanvasNode(node, fieldName);
  updateNode(
    node.id,
    node.values,
    node.data_context,
    node.style ?? null,
    immediate,
  );
}

/**
 * Show a field change on the canvas before the server's rendering arrives
 * (the tag, an attribute, or the text). Other changes show with the
 * server's rendering.
 *
 * @param {any} node
 * @param {string} fieldName
 */
export function previewCanvasNode(node, fieldName) {
  const element = getCanvasNode(node.id);
  const component = window.MCMS_EDITOR.componentRegister[node.component_id];

  if (!element || !component) {
    return;
  }

  if (component.html_tag?.[fieldName]) {
    updateCanvasTag(element, node);
    return;
  }

  const attributeName = component.attribute_fields?.[fieldName];
  if (attributeName) {
    updateCanvasAttribute(
      element,
      attributeName,
      component.fields[fieldName]?.type,
      node.values[fieldName],
    );
    return;
  }

  if (
    component.content_field === fieldName &&
    element.children.length === 0 &&
    !element.classList.contains("mcms-editor-editing")
  ) {
    element.textContent = node.values[fieldName] ?? "";
  }
}

/**
 * Set or remove one attribute of a canvas element.
 *
 * @param {Element} element
 * @param {string} attributeName
 * @param {string | undefined} fieldType
 * @param {unknown} value
 */
export function updateCanvasAttribute(
  element,
  attributeName,
  fieldType,
  value,
) {
  // The id attribute is how the canvas finds the node: never change it here.
  if (attributeName === "id") {
    return;
  }
  if (fieldType === "boolean") {
    if (value) {
      element.setAttribute(attributeName, "");
    } else {
      element.removeAttribute(attributeName);
    }
    return;
  }

  if (value === undefined || value === null || value === "") {
    element.removeAttribute(attributeName);
    return;
  }

  element.setAttribute(attributeName, String(value));
}

export function updateCanvasTag(element, node) {
  if (!state.canvasDocument) {
    return;
  }
  const tag = resolveHtmlTag(node);

  if (tag && element.tagName.toLowerCase() !== tag.toLowerCase()) {
    const newElement = state.canvasDocument.createElement(tag);

    // Preserve the attributes currently on the element.
    for (const attribute of element.attributes) {
      newElement.setAttribute(attribute.name, attribute.value);
    }

    // Preserve the existing children/content.
    while (element.firstChild) {
      newElement.appendChild(element.firstChild);
    }

    element.replaceWith(newElement);
  }
}

export function initializeCanvas() {
  state.canvasDocument = /** @type {HTMLIFrameElement} */ (
    iframe
  ).contentDocument;

  const canvas = state.canvasDocument.querySelector(".canvas-iframe");

  if (!canvas) {
    return;
  }

  canvas.addEventListener(
    "click",
    (event) => {
      event.preventDefault();
      event.stopPropagation();
    },
    true,
  );

  canvas.addEventListener(
    "pointerdown",
    (event) => {
      // Inside text being edited, the pointer places the caret.
      if (event.target.closest(".mcms-editor-editing")) {
        return;
      }
      const element = pageElementAt(event.target);

      if (!element || !canvas.contains(element)) {
        return;
      }

      event.preventDefault();
      event.stopPropagation();
      selectNode(element, element.id);
    },
    true,
  );

  // Double-click edits the text on the canvas.
  canvas.addEventListener("dblclick", (event) => {
    const element = pageElementAt(event.target);
    if (element && canvas.contains(element)) {
      event.preventDefault();
      startInlineEdit(element.id);
    }
  });
}

export function getCanvasNode(nodeId) {
  if (!state.canvasDocument) {
    return null;
  }
  return state.canvasDocument.getElementById(nodeId);
}

export function focusCanvasNode(nodeId) {
  const element = getCanvasNode(nodeId);

  const iframe = document.querySelector(".canvas-page");

  if (!element || !iframe) {
    return;
  }

  // The element's box is in the frame's coordinates.
  const rect = element.getBoundingClientRect();
  const view = state.canvasDocument?.defaultView;
  const isVisible =
    rect.top >= 0 && rect.bottom <= (view?.innerHeight ?? Infinity);

  if (!isVisible) {
    element.scrollIntoView({
      behavior: "smooth",
      block: "center",
      inline: "center",
    });
  }
}
