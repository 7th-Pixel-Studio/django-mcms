// @ts-check
/**
 * Dialogs to add tokens, styles and style properties.
 *
 * @module
 */

import {
  isValidThemePropertyIdentifier,
  isValidThemeTokenIdentifier,
} from "../core/values.js";
import { currentTheme } from "./context.js";
import { markThemeDirty } from "./dirty.js";
import {
  createThemeModalField,
  openThemeModal,
  showThemeModalFieldError,
} from "./modal.js";
import { compileThemePreview } from "./preview.js";
import { formatPropertyName, getRegistryItem } from "./properties.js";
import { createThemeTokenValueEditor } from "./token_editors.js";
import { renderThemeTree, selectThemeItem } from "./tree.js";

/**
 * Send an addition to the server, then show the item from the working copy
 * it returns (C75: the working copy is never changed here first). If the
 * server refuses it, its message is in the status bar and nothing changes.
 *
 * @param {Record<string, any>} operation
 * @param {string} type The tree branch (``tokens``, ``styles``).
 * @param {string} identifier The item to select.
 */
async function addThenShow(operation, type, identifier) {
  markThemeDirty();
  const result = await compileThemePreview(operation);
  if (result) {
    renderThemeTree();
    selectThemeItem(type, identifier);
  }
}

/* --------------------------------------------------------------------------
 * Add style property modal
 * -------------------------------------------------------------------------- */

/**
 * Opens the modal used to add a property to an existing style.
 *
 * @param {string} styleIdentifier
 */
export function openAddStylePropertyModal(styleIdentifier) {
  const stored = getRegistryItem(currentTheme().styles, styleIdentifier);
  const style =
    stored && typeof stored === "object" ? structuredClone(stored) : stored;

  if (!style || typeof style !== "object") {
    return;
  }

  const form = document.createElement("form");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
  });

  const propertyTypes = ["properties", "states", "responsive"];

  const responsiveTypes = ["2xl", "lg", "md", "sm", "xl"];
  const responsiveInput = document.createElement("select");
  responsiveTypes.forEach((type) => {
    const typeOption = document.createElement("option");
    typeOption.value = type;
    typeOption.textContent = type;
    responsiveInput.appendChild(typeOption);
  });
  responsiveInput.value = responsiveTypes[0];
  responsiveInput.style.display = "none";
  responsiveInput.addEventListener("change", (event) => {});

  const responsiveCategories = ["properties"];
  const responsiveCategoryInput = document.createElement("select");
  responsiveCategories.forEach((type) => {
    const typeOption = document.createElement("option");
    typeOption.value = type;
    typeOption.textContent = type;
    responsiveCategoryInput.appendChild(typeOption);
  });
  responsiveCategoryInput.value = responsiveCategories[0];
  responsiveCategoryInput.style.display = "none";
  responsiveCategoryInput.addEventListener("change", (event) => {});

  const typeInput = document.createElement("select");
  propertyTypes.forEach((type) => {
    const typeOption = document.createElement("option");
    typeOption.value = type;
    typeOption.textContent = type;
    typeInput.appendChild(typeOption);
  });
  typeInput.value = propertyTypes[0];
  typeInput.addEventListener("change", (event) => {
    if (/** @type {HTMLInputElement} */ (event.target).value == "responsive") {
      responsiveInput.style.display = "block";
      responsiveCategoryInput.style.display = "block";
    } else {
      responsiveInput.style.display = "none";
      responsiveCategoryInput.style.display = "none";
    }
  });

  form.append(typeInput);
  form.append(responsiveInput);
  form.append(responsiveCategoryInput);

  const propertyInput = document.createElement("input");
  propertyInput.type = "text";
  propertyInput.id = "mcms-style-property-name";
  propertyInput.placeholder = "background-color";
  propertyInput.autocomplete = "off";

  const propertyField = createThemeModalField("Property", propertyInput);

  const valueInput = document.createElement("input");
  valueInput.type = "text";
  valueInput.id = "mcms-style-property-value";
  valueInput.placeholder = "var(--color-accent)";

  const valueField = createThemeModalField("Value", valueInput);

  form.append(propertyField, valueField);

  openThemeModal({
    title: `Add Property to ${styleIdentifier}`,
    content: form,
    confirmLabel: "Add",
    onConfirm: () => {
      const styleType = typeInput.value.trim();
      const propertyName = propertyInput.value.trim();
      const propertyValue = valueInput.value.trim();

      const responsiveType = responsiveInput.value.trim();
      const responsiveCategory = responsiveCategoryInput.value.trim();

      if (!propertyName) {
        showThemeModalFieldError(propertyField, "Property name is required.");
        propertyInput.focus();
        return false;
      }

      if (styleType === "responsive") {
        if (!responsiveType) {
          showThemeModalFieldError(
            propertyField,
            "Responsive type is required.",
          );
          propertyInput.focus();
          return false;
        }
        if (!responsiveCategory) {
          showThemeModalFieldError(
            propertyField,
            "Responsive category is required.",
          );
          propertyInput.focus();
          return false;
        }
      }

      if (!isValidThemePropertyIdentifier(propertyName)) {
        showThemeModalFieldError(
          propertyField,
          "Use letters, numbers, underscores, and hyphens only.",
        );
        propertyInput.focus();
        return false;
      }

      if (!propertyValue) {
        showThemeModalFieldError(valueField, "Property value is required.");
        valueInput.focus();
        return false;
      }

      if (Object.prototype.hasOwnProperty.call(style, propertyName)) {
        showThemeModalFieldError(
          propertyField,
          "This property already exists.",
        );
        propertyInput.focus();
        return false;
      }

      if (styleType === "responsive") {
        if (!style[styleType]) {
          style[styleType] = {};
        }
        if (!style[styleType][responsiveType]) {
          style[styleType][responsiveType] = {};
        }
        if (!style[styleType][responsiveType][responsiveCategory]) {
          style[styleType][responsiveType][responsiveCategory] = {};
        }
        style[styleType][responsiveType][responsiveCategory][propertyName] =
          propertyValue;
      } else {
        if (!style[styleType]) {
          style[styleType] = {};
        }
        style[styleType][propertyName] = propertyValue;
      }

      void addThenShow(
        { section: "style", identifier: styleIdentifier, style },
        "styles",
        styleIdentifier,
      );

      return true;
    },
  });

  propertyInput.focus();
}

/* --------------------------------------------------------------------------
 * Create token modal
 * -------------------------------------------------------------------------- */

/**
 * Token types currently supported by the theme editor.
 */
export const THEME_TOKEN_TYPES = {
  COLOR: "color",
  LENGTH: "length",
  DURATION: "duration",
  SHADOW: "shadow",
  STRING: "string",
};

/**
 * Opens the modal used to create a new theme token.
 */
export function openCreateTokenModal() {
  const form = document.createElement("form");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
  });

  const identifierInput = document.createElement("input");
  identifierInput.type = "text";
  identifierInput.id = "mcms-token-identifier";
  identifierInput.placeholder = "color.primary";
  identifierInput.autocomplete = "off";

  const identifierField = createThemeModalField("Identifier", identifierInput);

  const typeSelect = document.createElement("select");
  typeSelect.id = "mcms-token-type";

  Object.entries(THEME_TOKEN_TYPES).forEach(([label, value]) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = formatPropertyName(label.toLowerCase());
    typeSelect.appendChild(option);
  });

  const typeField = createThemeModalField("Type", typeSelect);

  const valueContainer = document.createElement("div");

  form.append(identifierField, typeField, valueContainer);

  let valueEditor = null;

  function renderValueEditor(type) {
    valueContainer.innerHTML = "";
    valueEditor = createThemeTokenValueEditor(type);
    valueContainer.appendChild(valueEditor.field);
  }

  typeSelect.addEventListener("change", () => {
    renderValueEditor(typeSelect.value);
  });

  renderValueEditor(typeSelect.value);

  openThemeModal({
    title: "Create Token",
    content: form,
    confirmLabel: "Create",
    onConfirm: () => {
      const identifier = identifierInput.value.trim();

      if (!identifier) {
        showThemeModalFieldError(
          identifierField,
          "Token identifier is required.",
        );
        identifierInput.focus();
        return false;
      }

      if (!isValidThemeTokenIdentifier(identifier)) {
        showThemeModalFieldError(
          identifierField,
          "Use dot-separated letters, numbers, underscores, and hyphens.",
        );
        identifierInput.focus();
        return false;
      }

      const [group, ...rest] = identifier.split(".");
      if (
        Object.prototype.hasOwnProperty.call(
          currentTheme().tokens?.[group] ?? {},
          rest.join("."),
        )
      ) {
        showThemeModalFieldError(
          identifierField,
          "A token with this identifier already exists.",
        );
        identifierInput.focus();
        return false;
      }

      const value = valueEditor.getValue();

      if (!value.valid) {
        showThemeModalFieldError(valueEditor.field, value.error);
        valueEditor.focus();
        return false;
      }

      const splitIdentifier = identifier.split(".");
      const category = splitIdentifier[0];

      void addThenShow(
        {
          section: "token_add",
          identifier,
          token: { type: typeSelect.value, value: value.value },
        },
        "tokens",
        category,
      );

      return true;
    },
  });

  identifierInput.focus();
}

export function openCreateStyleModal() {
  const form = document.createElement("form");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
  });

  const identifierInput = document.createElement("input");
  identifierInput.type = "text";
  identifierInput.id = "mcms-style-identifier";
  identifierInput.placeholder = "article";
  identifierInput.autocomplete = "off";

  const identifierField = createThemeModalField("Identifier", identifierInput);

  // const typeSelect = document.createElement("select");
  // typeSelect.id = "mcms-style-type";

  // Object.entries(THEME_TOKEN_TYPES).forEach(([label, value]) => {
  //   const option = document.createElement("option");
  //   option.value = value;
  //   option.textContent = formatPropertyName(label.toLowerCase());
  //   typeSelect.appendChild(option);
  // });

  // const typeField = createThemeModalField("Type", typeSelect);

  // const valueContainer = document.createElement("div");

  form.append(identifierField);
  // form.append(identifierField, typeField, valueContainer);

  // let valueEditor = null;

  // function renderValueEditor(type) {
  //   valueContainer.innerHTML = "";
  //   valueEditor = createThemeTokenValueEditor(type);
  //   valueContainer.appendChild(valueEditor.field);
  // }

  // typeSelect.addEventListener("change", () => {
  //   renderValueEditor(typeSelect.value);
  // });

  // renderValueEditor(typeSelect.value);

  openThemeModal({
    title: "Create Style",
    content: form,
    confirmLabel: "Create",
    onConfirm: () => {
      const identifier = identifierInput.value.trim();

      if (!identifier) {
        showThemeModalFieldError(identifierField, "Style class is required.");
        identifierInput.focus();
        return false;
      }

      void addThenShow(
        { section: "style_add", identifier, style: {} },
        "styles",
        identifier,
      );

      return true;
    },
  });

  identifierInput.focus();
}

export { isValidThemePropertyIdentifier, isValidThemeTokenIdentifier };
