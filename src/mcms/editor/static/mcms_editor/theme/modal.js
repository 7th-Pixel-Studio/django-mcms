// @ts-check
/**
 * The theme editor's modal dialog.
 *
 * @module
 */

import { state } from "./state.js";

/**
 * Creates and opens a theme editor modal.
 *
 * The modal is created dynamically so that the page only needs one modal root.
 *
 * @param {Object} options
 * @param {string} options.title
 * @param {HTMLElement} options.content
 * @param {string} options.confirmLabel
 * @param {Function} options.onConfirm
 * @returns {HTMLElement}
 */
export function openThemeModal({ title, content, confirmLabel, onConfirm }) {
  closeThemeModal();

  const root = document.getElementById("mcms-theme-modal-root");

  if (!root) {
    console.error("MCMS theme modal root was not found.");
    return null;
  }

  const modal = document.createElement("div");
  modal.className = "mcms-theme-modal";
  modal.setAttribute("role", "dialog");
  modal.setAttribute("aria-modal", "true");

  const dialog = document.createElement("div");
  dialog.className = "mcms-theme-modal-dialog";

  const header = document.createElement("div");
  header.className = "mcms-theme-modal-header";

  const heading = document.createElement("h3");
  heading.textContent = title;

  const closeButton = document.createElement("button");
  closeButton.type = "button";
  closeButton.className = "mcms-theme-modal-close";
  closeButton.textContent = "×";
  closeButton.setAttribute("aria-label", "Close");

  closeButton.addEventListener("click", closeThemeModal);

  header.append(heading, closeButton);

  const body = document.createElement("div");
  body.className = "mcms-theme-modal-body";
  body.appendChild(content);

  const footer = document.createElement("div");
  footer.className = "mcms-theme-modal-footer";

  const cancelButton = document.createElement("button");
  cancelButton.type = "button";
  cancelButton.className = "mcms-theme-modal-button";
  cancelButton.textContent = "Cancel";
  cancelButton.addEventListener("click", closeThemeModal);

  const confirmButton = document.createElement("button");
  confirmButton.type = "button";
  confirmButton.className =
    "mcms-theme-modal-button mcms-theme-modal-button-primary";
  confirmButton.textContent = confirmLabel;

  confirmButton.addEventListener("click", () => {
    if (onConfirm()) {
      closeThemeModal();
    }
  });

  footer.append(cancelButton, confirmButton);

  dialog.append(header, body, footer);
  modal.appendChild(dialog);
  root.appendChild(modal);

  modal.addEventListener("click", (event) => {
    if (event.target === modal) {
      closeThemeModal();
    }
  });

  state.activeThemeModal = modal;

  document.addEventListener("keydown", handleThemeModalKeydown);

  return modal;
}

/**
 * Closes the currently active theme modal.
 */
export function closeThemeModal() {
  if (!state.activeThemeModal) {
    return;
  }

  state.activeThemeModal.remove();
  state.activeThemeModal = null;

  document.removeEventListener("keydown", handleThemeModalKeydown);
}

/**
 * Handles keyboard interaction with the active modal.
 *
 * Escape closes the modal.
 *
 * @param {KeyboardEvent} event
 */
export function handleThemeModalKeydown(event) {
  if (event.key === "Escape") {
    closeThemeModal();
  }
}

/**
 * Creates a standard modal field.
 *
 * @param {string} labelText
 * @param {HTMLElement} input
 * @returns {HTMLElement}
 */
export function createThemeModalField(labelText, input) {
  const field = document.createElement("div");
  field.className = "mcms-theme-modal-field";

  const label = document.createElement("label");
  label.textContent = labelText;

  if (input.id) {
    label.htmlFor = input.id;
  }

  field.append(label, input);

  return field;
}

/**
 * Displays a validation error for a modal field.
 *
 * @param {HTMLElement} field
 * @param {string} message
 */
export function showThemeModalFieldError(field, message) {
  let error = field.querySelector(".mcms-theme-modal-field-error");

  if (!error) {
    error = document.createElement("div");
    error.className = "mcms-theme-modal-field-error";
    field.appendChild(error);
  }

  error.textContent = message;
}

/**
 * Removes a validation error from a modal field.
 *
 * @param {HTMLElement} field
 */
export function clearThemeModalFieldError(field) {
  const error = field.querySelector(".mcms-theme-modal-field-error");

  if (error) {
    error.remove();
  }
}
