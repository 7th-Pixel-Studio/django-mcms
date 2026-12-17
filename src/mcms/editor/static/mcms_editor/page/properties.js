// @ts-check
/**
 * The Properties panel: fields of the selected node.
 *
 * @module
 */

import { choiceValue } from "../core/values.js";
import { ObjectEditor } from "../widgets/object_editor.js";
import { updateCanvasNode } from "./canvas.js";
import { renderDataContextEditor } from "./data_context.js";
import { attachDataPicker, attachTokenPicker } from "./pickers.js";
import { state } from "./state.js";

export const filePicker = new FilePicker({
  url: "/admin/files/picker/",
  uploadUrl: "/admin/files/picker/upload/",
  category: "image",

  onSelect(file) {
    state.selectedNode.values["src"] = file.url;
    updateCanvasNode(state.selectedNode, "src");
  },
});

export function displayNodeProperties(node) {
  const panel = document.querySelector(".properties-panel");

  if (!panel) {
    return;
  }

  panel.innerHTML = "";

  const component = window.MCMS_EDITOR.componentRegister[node.component_id];

  if (!component) {
    console.warn("Component definition not found:", node.component_id);
    return;
  }

  const title = document.createElement("div");
  title.textContent = node.component_id.toUpperCase();

  panel.appendChild(title);

  renderDataContextEditor(panel, node);

  Object.entries(component.fields).forEach(([name, params]) => {
    const type = params.type;
    const field = document.createElement("div");
    field.className = "property-field";

    const label = document.createElement("label");
    label.textContent = name;

    const input = createFieldInput(component, name, type, node.values[name]);
    input.dataset.field = name;
    const inputId = `mcms-field-${name}`;
    input.id = inputId;
    label.htmlFor = inputId;

    input.addEventListener("input", () => {
      if (type === "boolean") {
        node.values[name] = /** @type {HTMLInputElement} */ (input).checked;
      } else if (type === "integer") {
        node.values[name] = input.value === "" ? null : Number(input.value);
      } else if (type === "choice") {
        node.values[name] = choiceValue(input.value, params.values);
      } else {
        node.values[name] = input.value;
      }

      updateCanvasNode(node, name);
    });

    field.appendChild(label);

    if (
      (node.component_id === "image" ||
        node.component_id === "video" ||
        node.component_id === "audio") &&
      name === "src"
    ) {
      const imgBtn = document.createElement("button");
      imgBtn.type = "button";
      imgBtn.textContent = "Select " + node.component_id;
      imgBtn.id = "select-image";
      imgBtn.addEventListener("click", () => {
        if (node.component_id === "image") {
          filePicker.category = "image";
          filePicker.open();
        } else if (node.component_id === "video") {
          filePicker.category = "video";
          filePicker.open();
        } else if (node.component_id === "audio") {
          filePicker.category = "audio";
          filePicker.open();
        }
      });
      field.appendChild(imgBtn);
    }

    field.appendChild(input);

    if (["text", "long_text", "url"].includes(type) && name !== "id") {
      attachDataPicker(
        field,
        /** @type {HTMLInputElement | HTMLTextAreaElement} */ (input),
        node.id,
      );
    }

    panel.appendChild(field);
  });

  const styleField = document.createElement("fieldset");
  // styleField.className = "property-field";

  const styleEditor = new ObjectEditor(styleField, "Style", {
    value: node.style ?? {},

    onChange: (updatedProperties, immediate = false) => {
      // Keep your existing editor state synchronized.
      node.style = updatedProperties;
      updateCanvasNode(node, "style", immediate);
    },

    onError: (error) => {
      console.error("Failed to update style properties.", error);
    },
  });

  attachTokenPicker(styleField);

  panel.appendChild(styleField);
}

export function createFieldInput(component, name, type, value) {
  if (type === "text") {
    const input = document.createElement("input");
    input.type = "text";
    input.value = value ?? "";

    if (name == "id") {
      input.readOnly = true;
      input.disabled = true;
    }

    return input;
  }

  if (type === "url") {
    // Text, not type=url: relative links (/about/) and data expressions are fine.
    const input = document.createElement("input");
    input.type = "text";
    input.inputMode = "url";
    input.spellcheck = false;
    input.autocomplete = "off";
    input.value = value ?? "";

    return input;
  }

  if (type === "code") {
    const input = document.createElement("textarea");
    input.className = "mcms-code-field";
    input.spellcheck = false;
    input.value = value ?? "";

    return input;
  }

  if (type === "long_text") {
    const input = document.createElement("textarea");
    input.value = value ?? "";

    return input;
  }

  if (type === "integer") {
    const input = document.createElement("input");
    input.type = "number";
    input.value = value ?? "";

    return input;
  }

  if (type === "boolean") {
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = Boolean(value);

    return input;
  }

  if (type === "choice") {
    const select = document.createElement("select");

    const options = component.fields[name]?.choices;

    if (!options) {
      console.warn(
        `No html_tag options found for choice field: ${component.metadata?.identifier}.${name}}`,
      );
      return select;
    }

    Object.entries(options).forEach(([optionValue, optionLabel]) => {
      const option = document.createElement("option");

      option.value = optionValue;
      option.textContent = optionLabel;
      option.selected = String(value) === String(optionValue);

      select.appendChild(option);
    });

    return select;
  }

  const input = document.createElement("textarea");
  input.value = value ?? "";
  console.warn(
    `Unknown field type: ${type} for field: ${component.metadata?.identifier}.${name}`,
  );

  return input;
}
