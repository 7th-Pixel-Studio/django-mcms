// @ts-check
/**
 * An element's Access section, and the canvas's "Preview as".
 *
 * - **Access**: who sees the element: everyone, guests, signed-in
 *   visitors, staff, members of groups, or visitors matching a condition on
 *   a viewer field. Stored in the element's values (``access``,
 *   ``access_groups``, ``access_field``, ``access_operator``,
 *   ``access_value``); the server applies it for every visitor.
 * - **Preview as**: hides, on the canvas only, the elements a kind of
 *   visitor would not see. Elements with a rule are outlined.
 *
 * @module
 */

import { previewChoices, shownFor } from "../core/access.js";
import { updateCanvasNode } from "./canvas.js";
import { state } from "./state.js";

/** The values of the Access section (``mcms.components.global_fields``). */
export const ACCESS_FIELDS = [
  "access",
  "access_groups",
  "access_field",
  "access_operator",
  "access_value",
];

/**
 * Read an optional ``json_script`` value.
 *
 * @template T
 * @param {string} id
 * @param {T} fallback
 * @returns {T}
 */
function readOptional(id, fallback) {
  const element = document.getElementById(id);
  return element
    ? (JSON.parse(element.textContent ?? "null") ?? fallback)
    : fallback;
}

/**
 * Audiences, operators and the site's groups.
 *
 * @type {{audiences: [string, string][], operators: [string, string][], groups: string[]}}
 */
export const accessOptions = readOptional("mcms-editor-access", {
  audiences: [],
  operators: [],
  groups: [],
});

/**
 * Draw the Access section.
 *
 * @param {HTMLElement} panel
 * @param {any} node
 */
export function renderAccessEditor(panel, node) {
  const section = document.createElement("details");
  section.className = "property-section mcms-access-editor";
  const audienceValue = node.values.access || "everyone";
  section.open = audienceValue !== "everyone";

  const summary = document.createElement("summary");
  summary.textContent = "Access";
  section.appendChild(summary);

  const note = document.createElement("p");
  note.className = "mcms-motion-note";
  note.textContent =
    "Who sees this element and what it holds. Checked on the server: " +
    "others never receive it.";
  section.appendChild(note);

  const audience = select(accessOptions.audiences, audienceValue);
  const groups = textInput(node.values.access_groups, "Members, Volunteers");
  groups.setAttribute("list", "mcms-access-group-names");
  const field = textInput(node.values.access_field, "tier");
  const operator = select(
    accessOptions.operators,
    node.values.access_operator || "equals",
  );
  const value = textInput(node.values.access_value, "gold");

  const groupList = document.createElement("datalist");
  groupList.id = "mcms-access-group-names";
  for (const name of accessOptions.groups) {
    groupList.appendChild(new Option(name, name));
  }

  const groupsRow = row("Groups", "access_groups", groups);
  const conditionRows = [
    row("Viewer field", "access_field", field),
    row("Comparison", "access_operator", operator),
    row("Value", "access_value", value),
  ];
  section.append(
    row("Who sees it", "access", audience),
    groupsRow,
    groupList,
    ...conditionRows,
  );

  /** Show the fields the audience uses. */
  function refresh() {
    groupsRow.hidden = audience.value !== "groups";
    for (const conditionRow of conditionRows) {
      conditionRow.hidden = audience.value !== "condition";
    }
  }
  refresh();

  audience.addEventListener("change", () => {
    node.values.access = audience.value;
    refresh();
    updateCanvasNode(node, "access", true);
  });
  operator.addEventListener("change", () => {
    node.values.access_operator = operator.value;
    updateCanvasNode(node, "access_operator", true);
  });
  for (const [input, name] of /** @type {const} */ ([
    [groups, "access_groups"],
    [field, "access_field"],
    [value, "access_value"],
  ])) {
    input.addEventListener("input", () => {
      node.values[name] = input.value.trim();
      updateCanvasNode(node, name);
    });
  }

  panel.appendChild(section);
}

/* --------------------------------------------------------------------------
 * Preview as
 * -------------------------------------------------------------------------- */

/** The current preview choice ("" for everyone). */
let previewChoice = "";

/** Hide, on the canvas, what the chosen visitor would not see. */
export function applyPreviewAs() {
  const canvas = state.canvasDocument;
  if (!canvas) {
    return;
  }
  for (const element of canvas.querySelectorAll("[data-mcms-access]")) {
    const shown = shownFor(
      element.getAttribute("data-mcms-access"),
      element.getAttribute("data-mcms-access-groups"),
      previewChoice,
    );
    element.classList.toggle("mcms-preview-hidden", !shown);
  }
}

/** Fill the "Preview as" select and keep the canvas in step with it. */
export function setupPreviewAs() {
  const choice = /** @type {HTMLSelectElement | null} */ (
    document.getElementById("mcms-preview-as")
  );
  if (!choice) {
    return;
  }
  choice.innerHTML = "";
  for (const [value, label] of previewChoices(accessOptions.groups)) {
    choice.appendChild(new Option(label, value));
  }
  choice.addEventListener("change", () => {
    previewChoice = choice.value;
    applyPreviewAs();
  });

  const iframe = document.getElementById("mcms-editor-canvas");
  /** @type {MutationObserver | null} */
  let observer = null;
  const watch = () => {
    observer?.disconnect();
    const canvas = /** @type {HTMLIFrameElement} */ (iframe)?.contentDocument;
    if (!canvas?.body) {
      return;
    }
    // The canvas changes as elements are edited: apply the choice again.
    observer = new MutationObserver(() => applyPreviewAs());
    observer.observe(canvas.body, { childList: true, subtree: true });
    applyPreviewAs();
  };
  iframe?.addEventListener("load", watch);
  watch();
}

/**
 * A labelled row.
 *
 * @param {string} text
 * @param {string} name
 * @param {HTMLElement} input
 * @returns {HTMLElement}
 */
function row(text, name, input) {
  const field = document.createElement("div");
  field.className = "property-field";
  const label = document.createElement("label");
  label.textContent = text;
  input.id = `mcms-field-${name}`;
  input.dataset.field = name;
  label.htmlFor = input.id;
  field.append(label, input);
  return field;
}

/**
 * A select of ``[value, label]`` options.
 *
 * @param {[string, string][]} options
 * @param {string} value
 * @returns {HTMLSelectElement}
 */
function select(options, value) {
  const element = document.createElement("select");
  for (const [optionValue, label] of options) {
    const option = new Option(label, optionValue);
    option.selected = optionValue === value;
    element.appendChild(option);
  }
  return element;
}

/**
 * A text input.
 *
 * @param {string | undefined} value
 * @param {string} placeholder
 * @returns {HTMLInputElement}
 */
function textInput(value, placeholder) {
  const input = document.createElement("input");
  input.type = "text";
  input.value = value ?? "";
  input.placeholder = placeholder;
  input.spellcheck = false;
  input.autocomplete = "off";
  return input;
}
