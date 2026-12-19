// @ts-check
/**
 * Value inputs for each token type (colour, length, duration, text).
 *
 * @module
 */

import { normalizeColorValue } from "../core/values.js";
import { THEME_TOKEN_TYPES } from "./create.js";

/**
 * Creates the appropriate value editor for a token type.
 *
 * @param {string} type
 * @returns {{
 *   field: HTMLElement,
 *   getValue: Function,
 *   focus: Function
 * }}
 */
export function createThemeTokenValueEditor(type) {
  if (type === THEME_TOKEN_TYPES.COLOR) {
    return createColorTokenEditor();
  }

  if (type === THEME_TOKEN_TYPES.LENGTH) {
    return createLengthTokenEditor();
  }

  if (type === THEME_TOKEN_TYPES.DURATION) {
    return createDurationTokenEditor();
  }

  if (type === THEME_TOKEN_TYPES.SHADOW) {
    return createTextTokenEditor(
      "Value",
      "0 2px 8px rgba(0, 0, 0, 0.15)",
      true,
    );
  }

  return createTextTokenEditor("Value", "Enter token value", false);
}

/* --------------------------------------------------------------------------
 * Color token editor
 * -------------------------------------------------------------------------- */

/**
 * Creates the value editor for a color token.
 *
 * Native color inputs only support opaque #RRGGBB values. This editor
 * therefore keeps the editable representation as a six-digit hex value.
 *
 * @returns {{
 *   field: HTMLElement,
 *   getValue: Function,
 *   focus: Function
 * }}
 */
export function createColorTokenEditor() {
  const field = document.createElement("div");
  field.className = "mcms-theme-modal-field";

  const label = document.createElement("label");
  label.textContent = "Value";

  const row = document.createElement("div");
  row.className = "mcms-theme-modal-color-row";

  const colorInput = document.createElement("input");
  colorInput.type = "color";
  colorInput.value = "#000000";

  const textInput = document.createElement("input");
  textInput.type = "text";
  textInput.placeholder = "#ffffff";

  colorInput.addEventListener("input", () => {
    textInput.value = colorInput.value;
  });

  textInput.addEventListener("input", () => {
    const normalized = normalizeColorValue(textInput.value);

    if (normalized) {
      colorInput.value = normalized;
    }
  });

  row.append(colorInput, textInput);
  field.append(label, row);

  return {
    field,

    getValue() {
      const value = normalizeColorValue(textInput.value);

      if (!value) {
        return {
          valid: false,
          error: "Enter a valid #RRGGBB color.",
        };
      }

      return {
        valid: true,
        value,
      };
    },

    focus() {
      textInput.focus();
    },
  };
}

/* --------------------------------------------------------------------------
 * Length token editor
 * -------------------------------------------------------------------------- */

/**
 * Creates the value editor for a length token.
 *
 * @returns {{
 *   field: HTMLElement,
 *   getValue: Function,
 *   focus: Function
 * }}
 */
export function createLengthTokenEditor() {
  return createNumericUnitTokenEditor("Value", [
    "px",
    "rem",
    "em",
    "%",
    "vw",
    "vh",
  ]);
}

/**
 * Creates the value editor for a duration token.
 *
 * @returns {{
 *   field: HTMLElement,
 *   getValue: Function,
 *   focus: Function
 * }}
 */
export function createDurationTokenEditor() {
  return createNumericUnitTokenEditor("Value", ["ms", "s"]);
}

/**
 * Creates a numeric value + unit editor.
 *
 * @param {string} labelText
 * @param {string[]} units
 * @returns {{
 *   field: HTMLElement,
 *   getValue: Function,
 *   focus: Function
 * }}
 */
export function createNumericUnitTokenEditor(labelText, units) {
  const field = document.createElement("div");
  field.className = "mcms-theme-modal-field";

  const label = document.createElement("label");
  label.textContent = labelText;

  const row = document.createElement("div");
  row.className = "mcms-theme-modal-unit-row";

  const numberInput = document.createElement("input");
  numberInput.type = "number";
  numberInput.step = "any";
  numberInput.placeholder = "16";

  const unitSelect = document.createElement("select");

  units.forEach((unit) => {
    const option = document.createElement("option");
    option.value = unit;
    option.textContent = unit;
    unitSelect.appendChild(option);
  });

  row.append(numberInput, unitSelect);
  field.append(label, row);

  return {
    field,

    getValue() {
      const value = numberInput.value.trim();

      if (!value) {
        return {
          valid: false,
          error: "A numeric value is required.",
        };
      }

      const number = Number(value);

      if (!Number.isFinite(number)) {
        return {
          valid: false,
          error: "Enter a valid number.",
        };
      }

      return {
        valid: true,
        value: `${number}${unitSelect.value}`,
      };
    },

    focus() {
      numberInput.focus();
    },
  };
}

/* --------------------------------------------------------------------------
 * Generic text token editor
 * -------------------------------------------------------------------------- */

/**
 * Creates a generic text-based token editor.
 *
 * @param {string} labelText
 * @param {string} placeholder
 * @param {boolean} longText
 * @returns {{
 *   field: HTMLElement,
 *   getValue: Function,
 *   focus: Function
 * }}
 */
export function createTextTokenEditor(labelText, placeholder, longText) {
  const field = document.createElement("div");
  field.className = "mcms-theme-modal-field";

  const label = document.createElement("label");
  label.textContent = labelText;

  const input = longText
    ? document.createElement("textarea")
    : document.createElement("input");

  if (!longText) {
    /** @type {HTMLInputElement} */ (input).type = "text";
  }

  input.placeholder = placeholder;

  field.append(label, input);

  return {
    field,

    getValue() {
      const value = input.value.trim();

      if (!value) {
        return {
          valid: false,
          error: "A value is required.",
        };
      }

      return {
        valid: true,
        value,
      };
    },

    focus() {
      input.focus();
    },
  };
}

export { normalizeColorValue };
