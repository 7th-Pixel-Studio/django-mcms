// @ts-check
/**
 * The Properties panel: fields of the selected node.
 *
 * @module
 */

import { choiceValue, numberFieldValue } from "../core/values.js";
import { addPanelSearch, markSearchable } from "../shared/panel_search.js";
import { StyleEditor } from "../widgets/style_editor.js";
import { updateCanvasNode } from "./canvas.js";
import { breakpoints, menus, sections, styleStates } from "./context.js";
import { detachSection } from "./operations.js";
import { ACCESS_FIELDS, renderAccessEditor } from "./access.js";
import { renderDataContextEditor } from "./data_context.js";
import {
  MOTION_FIELDS,
  renderEffectsEditor,
  renderMotionEditor,
} from "./motion.js";
import {
  attachDataPicker,
  attachPaginationKeyPicker,
  attachTokenPicker,
} from "./pickers.js";
import { state } from "./state.js";

export const filePicker = new FilePicker({
  category: "image",

  onSelect(file) {
    const node = state.selectedNode;
    node.values["src"] = file.url;
    // An image without alt text of its own takes the file's (the page also
    // falls back to it when rendering; here the editor can see and change it).
    const altEmpty = !String(node.values["alt"] ?? "").trim();
    if (node.component_id === "image" && altEmpty && file.alt_text) {
      node.values["alt"] = file.alt_text;
      updateCanvasNode(node, "alt");
      displayNodeProperties(node);
    }
    updateCanvasNode(node, "src");
  },
});

/**
 * What is typed in the panel's search, kept while the same element stays
 * selected (the panel is drawn again after some changes).
 */
const search = { nodeId: "", text: "" };

/**
 * The Shared section element's field: the site's sections to choose from,
 * and buttons to edit the section or make it part of this page.
 *
 * @param {HTMLElement} field
 * @param {any} node
 * @param {HTMLElement} input
 */
function attachSectionChoices(field, node, input) {
  const list = document.createElement("datalist");
  list.id = "mcms-section-choices";
  sections.forEach((section) => {
    const option = document.createElement("option");
    option.value = section.identifier;
    option.label = section.published
      ? section.name
      : `${section.name} (not published yet)`;
    list.appendChild(option);
  });
  input.setAttribute("list", list.id);
  field.appendChild(list);

  const help = document.createElement("p");
  help.className = "property-help";
  help.textContent = sections.length
    ? "The section's identifier. Its content is edited once, in its own editor, and shows on every page that places it."
    : "This site has no shared sections yet: add one in MCMS Shared sections.";
  field.appendChild(help);

  const chosen = () =>
    sections.find(
      (section) =>
        section.identifier === String(node.values.section ?? "").trim(),
    );

  const edit = document.createElement("button");
  edit.type = "button";
  edit.textContent = "Edit shared section";
  edit.title = "Opens the section's editor in a new tab";
  edit.addEventListener("click", () => {
    const section = chosen();
    if (section) {
      window.open(section.edit_url, "_blank", "noopener");
    }
  });

  const detach = document.createElement("button");
  detach.type = "button";
  detach.textContent = "Make it part of this page";
  detach.title =
    "Replaces the shared section with a copy of its content, which then changes only on this page";
  detach.addEventListener("click", () => {
    const section = chosen();
    if (
      section &&
      window.confirm(
        `Copy "${section.name}" into this page? The copy stops following changes to the shared section.`,
      )
    ) {
      void detachSection(node.id);
    }
  });

  const update = () => {
    const section = chosen();
    edit.disabled = !section;
    detach.disabled = !section || !section.published;
  };
  input.addEventListener("input", update);
  update();

  const actions = document.createElement("div");
  actions.className = "property-actions";
  actions.append(edit, detach);
  field.appendChild(actions);
}

/**
 * The Menu element's field: the site's menus to choose from, and a button
 * that opens the chosen menu in the admin.
 *
 * @param {HTMLElement} field
 * @param {any} node
 * @param {HTMLElement} input
 */
function attachMenuChoices(field, node, input) {
  const list = document.createElement("datalist");
  list.id = "mcms-menu-choices";
  menus.forEach((menu) => {
    const option = document.createElement("option");
    option.value = menu.identifier;
    option.label = menu.name;
    list.appendChild(option);
  });
  input.setAttribute("list", list.id);
  field.appendChild(list);

  const help = document.createElement("p");
  help.className = "property-help";
  help.textContent = menus.length
    ? "The menu's identifier. Its links are edited in MCMS Menus."
    : "This site has no menus yet: add one in MCMS Menus.";
  field.appendChild(help);

  const chosen = () =>
    menus.find(
      (menu) => menu.identifier === String(node.values.menu ?? "").trim(),
    );
  const edit = document.createElement("button");
  edit.type = "button";
  edit.textContent = "Edit menu";
  edit.title = "Opens the menu's links in the admin, in a new tab";
  edit.addEventListener("click", () => {
    const menu = chosen();
    if (menu) {
      window.open(menu.edit_url, "_blank", "noopener");
    }
  });
  const update = () => {
    edit.disabled = !chosen();
  };
  input.addEventListener("input", update);
  update();

  const actions = document.createElement("div");
  actions.className = "property-actions";
  actions.append(edit);
  field.appendChild(actions);
}

export function displayNodeProperties(node) {
  const panel = /** @type {HTMLElement | null} */ (
    document.querySelector(".properties-panel")
  );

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

  // A data context change changes the data the fields can insert: redraw
  // them (not the data context editor, which redraws itself).
  renderDataContextEditor(panel, node, {
    onStructureChange: () => {
      if (state.selectedNode === node) {
        refreshFieldPickers(panel, node);
      }
    },
  });

  Object.entries(component.fields).forEach(([name, params]) => {
    // The animation fields have their own section, below the style.
    if (MOTION_FIELDS.includes(name) || ACCESS_FIELDS.includes(name)) {
      return;
    }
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
      } else if (NUMBER_TYPES.includes(type)) {
        // A number, or a data expression that gives one.
        const read = numberFieldValue(input.value, {
          integer: type === "integer",
        });
        input.classList.toggle("mcms-invalid", !read.valid);
        input.setAttribute("aria-invalid", String(!read.valid));
        if (!read.valid) {
          return;
        }
        node.values[name] = read.value;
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

    if (node.component_id === "shared_section" && name === "section") {
      attachSectionChoices(field, node, input);
    }
    if (node.component_id === "menu" && name === "menu") {
      attachMenuChoices(field, node, input);
    }

    attachFieldPicker(field, node, name, type, input);
    // The search filters by the field's name; a shown field keeps its value
    // and menus.
    markSearchable(field, name);

    panel.appendChild(field);
  });

  const styleField = document.createElement("fieldset");

  // Properties, states and responsive rules in collapsible sections.
  const styleEditor = new StyleEditor(styleField, {
    value: node.style ?? null,
    states: styleStates,
    breakpoints,
    onChange: (style, immediate) => {
      node.style = style;
      updateCanvasNode(node, "style", immediate);
    },
  });

  attachTokenPicker(styleField);
  // The Style box is found as "style"; the search does not look inside it.
  markSearchable(styleField, "style");

  panel.appendChild(styleField);

  // The element's effects are part of its style; its animation has its own
  // fields. Neither is filtered by the search.
  renderEffectsEditor(panel, node, styleEditor);
  renderMotionEditor(panel, node);
  renderAccessEditor(panel, node);

  // Filters the component's fields by name. The Data Context box always
  // stays, and nothing inside it or the Style box is filtered.
  if (search.nodeId !== node.id) {
    search.nodeId = node.id;
    search.text = "";
  }
  addPanelSearch(panel, {
    value: search.text,
    placeholder: "Search properties…",
    after: title,
    onSearch: (text) => {
      search.text = text;
    },
  });
}

/** Field types edited as a number (or a data expression). */
const NUMBER_TYPES = ["integer", "float"];

/**
 * Add the menu that suits a field: the page's pagination keys for a
 * navigation button's ``data-key``, Insert data for text and number fields.
 *
 * @param {HTMLElement} field
 * @param {any} node
 * @param {string} name
 * @param {string} type
 * @param {HTMLElement} input
 */
function attachFieldPicker(field, node, name, type, input) {
  if (name === "id") {
    return;
  }
  if (node.component_id === "navigation_button" && name === "data-key") {
    attachPaginationKeyPicker(
      field,
      /** @type {HTMLInputElement} */ (input),
      node.id,
    );
    return;
  }
  if (["text", "long_text", "url", ...NUMBER_TYPES].includes(type)) {
    attachDataPicker(
      field,
      /** @type {HTMLInputElement | HTMLTextAreaElement} */ (input),
      node.id,
    );
  }
}

/**
 * Draw the fields' menus again (their choices depend on the data contexts).
 *
 * @param {HTMLElement} panel
 * @param {any} node
 */
function refreshFieldPickers(panel, node) {
  const component = window.MCMS_EDITOR.componentRegister[node.component_id];
  for (const field of panel.querySelectorAll(":scope > .property-field")) {
    const input = /** @type {HTMLElement | null} */ (
      field.querySelector("[data-field]")
    );
    const name = input?.dataset.field;
    if (!input || !name || !component?.fields[name]) {
      continue;
    }
    field
      .querySelectorAll(":scope > .mcms-data-picker")
      .forEach((menu) => menu.remove());
    attachFieldPicker(
      /** @type {HTMLElement} */ (field),
      node,
      name,
      component.fields[name].type,
      input,
    );
  }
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

  if (NUMBER_TYPES.includes(type)) {
    // Text, not type=number: a data expression (--page.pages--) is fine too.
    const input = document.createElement("input");
    input.type = "text";
    input.inputMode = type === "integer" ? "numeric" : "decimal";
    input.spellcheck = false;
    input.autocomplete = "off";
    input.placeholder = "A number or --data--";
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
