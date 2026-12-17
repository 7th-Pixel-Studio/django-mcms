/**
 * MCMS Popup Editor Integration
 *
 * Reveals a popup while it or one of its descendants is selected.
 * Hides all other popups while editing.
 *
 * This plugin does not modify the page editor or the editor's
 * existing selection and border implementation.
 */
(() => {
  "use strict";

  const POPUP_COMPONENTS = new Set(["modal", "dialog", "toast", "alert"]);

  const PREVIEW_ATTRIBUTE = "data-mcms-editor-popup-preview";
  const HIDDEN_ATTRIBUTE = "data-mcms-editor-popup-hidden";
  const STYLE_ID = "mcms-popup-editor-styles";

  const iframe = document.getElementById("mcms-editor-canvas");
  const tree = document.querySelector(".render-tree");

  if (!iframe || !tree || !window.MCMS_EDITOR) {
    console.warn("MCMS Popup Editor: Required editor elements were not found.");
    return;
  }

  /**
   * Return the current iframe document, if available.
   */
  function getCanvasDocument() {
    return iframe.contentDocument;
  }

  /**
   * Get all popup nodes registered in the editor.
   */
  function getPopupNodes() {
    return Object.values(window.MCMS_EDITOR.nodes).filter((node) =>
      POPUP_COMPONENTS.has(node.component_id),
    );
  }

  /**
   * Walk upwards from a selected node until a popup is found.
   *
   * parentMapping is expected to map child node IDs to parent
   * node IDs, as used by the existing editor.
   */
  function findContainingPopup(nodeId) {
    const nodes = window.MCMS_EDITOR.nodes;
    const parentMapping = window.MCMS_EDITOR.parentMapping;

    let currentId = nodeId;
    const visited = new Set();

    while (currentId && !visited.has(currentId)) {
      visited.add(currentId);

      const node = nodes[currentId];

      if (!node) {
        return null;
      }

      if (POPUP_COMPONENTS.has(node.component_id)) {
        return node;
      }

      currentId = parentMapping[currentId];
    }

    return null;
  }

  /**
   * Add editor-only styles to the iframe document.
   *
   * These rules control popup visibility without changing the
   * editor's selected-object classes or border styling.
   */
  function initializeCanvasStyles() {
    const document = getCanvasDocument();

    if (!document?.head) {
      return;
    }

    if (!document.getElementById(STYLE_ID)) {
      const style = document.createElement("style");

      style.id = STYLE_ID;
      style.textContent = `
        [${HIDDEN_ATTRIBUTE}="true"] {
          display: none !important;
        }

        [${PREVIEW_ATTRIBUTE}="true"] {
          display: block !important;
          visibility: visible !important;
          opacity: 1 !important;
        }

        dialog[${PREVIEW_ATTRIBUTE}="true"] {
          position: relative !important;
          inset: auto !important;
          margin: 1rem auto !important;
          max-width: min(90%, 48rem);
        }
      `;

      document.head.appendChild(style);
    }

    synchronizeSelection();
  }

  /**
   * Synchronize popup visibility with the currently selected node.
   *
   * All popups start hidden. Only the popup containing the selected
   * node is revealed. The selected node itself remains selected
   * through the editor's existing selection mechanism.
   */
  function synchronizeSelection() {
    const document = getCanvasDocument();

    if (!document) {
      return;
    }

    const selectedTreeNode = tree.querySelector(
      ".render-tree-node.is-selected",
    );

    const selectedNodeId = selectedTreeNode?.dataset.nodeId ?? null;

    const containingPopup = selectedNodeId
      ? findContainingPopup(selectedNodeId)
      : null;

    const activePopupId = containingPopup?.id ?? null;

    // Hide every popup first, including alerts and toasts.
    for (const popupNode of getPopupNodes()) {
      const popupElement = document.getElementById(popupNode.id);

      if (!popupElement) {
        continue;
      }

      if (popupNode.id === activePopupId) {
        popupElement.removeAttribute(HIDDEN_ATTRIBUTE);
        popupElement.setAttribute(PREVIEW_ATTRIBUTE, "true");
      } else {
        popupElement.removeAttribute(PREVIEW_ATTRIBUTE);
        popupElement.setAttribute(HIDDEN_ATTRIBUTE, "true");
      }
    }
  }

  /**
   * Observe changes to the selected component in the editor tree.
   *
   * This also works when the tree is rebuilt, provided its
   * .render-tree container remains the same element.
   */
  const observer = new MutationObserver(() => {
    synchronizeSelection();
  });

  observer.observe(tree, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeFilter: ["class"],
  });

  // The iframe document is replaced whenever the canvas is rerendered.
  // Reinstall the editor styles and restore the selected popup afterward.
  iframe.addEventListener("load", initializeCanvasStyles);

  // Also initialize immediately if the canvas already exists.
  initializeCanvasStyles();

  /**
   * Expose a small lifecycle API for future plugin integration.
   */
  window.MCMS_POPUP_EDITOR = {
    synchronize: synchronizeSelection,

    destroy() {
      observer.disconnect();
      iframe.removeEventListener("load", initializeCanvasStyles);

      const document = getCanvasDocument();

      if (document) {
        for (const popupNode of getPopupNodes()) {
          const element = document.getElementById(popupNode.id);

          element?.removeAttribute(PREVIEW_ATTRIBUTE);
          element?.removeAttribute(HIDDEN_ATTRIBUTE);
        }

        document.getElementById(STYLE_ID)?.remove();
      }

      delete window.MCMS_POPUP_EDITOR;
    },
  };
})();
