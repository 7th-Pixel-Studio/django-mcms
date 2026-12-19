// @ts-check
/**
 * The preview canvas and its viewports.
 *
 * @module
 */

import { viewportButtons } from "./main.js";
import { state } from "./state.js";

export const iframe = document.getElementById("mcms-editor-canvas");

/* --------------------------------------------------------------------------
 * Theme preview
 * -------------------------------------------------------------------------- */

export function renderCanvas(documentHTML, css) {
  if (!iframe) {
    return;
  }

  /** @type {HTMLIFrameElement} */ (iframe).srcdoc = `
    <!DOCTYPE html>
    <html lang="en">
      <head>
        <meta charset="UTF-8">
        <style id="mcms-editor-theme">
          ${css ?? ""}
        </style>
        <style id="mcms-editor-canvas-controls">
          [id] {
            cursor: default;
          }
        </style>
      </head>
      <body>
        <div class="root canvas-iframe">
          ${documentHTML ?? ""}
        </div>
      </body>
    </html>
  `;
}

export function initializeCanvas() {
  if (!iframe) {
    return;
  }

  iframe.addEventListener("load", () => {
    state.canvasDocument = /** @type {HTMLIFrameElement} */ (
      iframe
    ).contentDocument;

    const canvas = state.canvasDocument.querySelector(".canvas-iframe");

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
        const element = event.target.closest("[id]");
        event.preventDefault();
        event.stopPropagation();
      },
      true,
    );
  });
}

export function replaceCanvasThemeCSS(css) {
  if (!state.canvasDocument) {
    return;
  }

  let style = state.canvasDocument.getElementById("mcms-editor-theme");

  if (!style) {
    style = state.canvasDocument.createElement("style");
    style.id = "mcms-editor-theme";
    state.canvasDocument.head.appendChild(style);
  }

  style.textContent = css;
}

/* --------------------------------------------------------------------------
 * Viewport
 * -------------------------------------------------------------------------- */

export function setViewport(viewport) {
  const widths = {
    desktop: "100%",
    tablet: "768px",
    mobile: "375px",
  };

  const width = widths[viewport];

  if (!width || !iframe) {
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
