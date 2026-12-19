// @ts-check
/**
 * The data context editor in the Properties panel.
 *
 * A data context loads data for an element and its children:
 *
 * - **Type** says where the data comes from;
 * - **Source** is chosen to suit the type: a database source from a list
 *   (*Internal*), what an ancestor loaded from a list (*Context*), a file
 *   path (*Json*) or the search words (*Search*);
 * - **Context** names the data for expressions (``--post.title--``);
 * - **Query** narrows it down, with a button for each known part
 *   (``widgets/query_editor.js``).
 *
 * Every handler reads the element's *current* data context. Before C58 they
 * used the one the panel was drawn with, which was ``null`` for an element
 * without data: after choosing *Internal*, the source and context typed next
 * were written nowhere, so nothing was saved until the element was selected
 * again.
 *
 * @module
 */

import {
  contextSourceChoices,
  describeContexts,
  lookupFields,
  sourceFields,
} from "../core/data.js";
import { QueryEditor } from "../widgets/query_editor.js";
import { dataContextTypes } from "./context.js";
import { performTreeOperation, scheduleNodeUpdate } from "./operations.js";
import { attachDataPicker } from "./pickers.js";

/** Default source of a new *Search* context: the words of ``?q=``. */
const SEARCH_SOURCE = "--query.q--";

/** The "type an expression" choice of the Context source list. */
const OTHER = "__other__";

/**
 * Draw the data context editor into ``panel``.
 *
 * @param {HTMLElement} panel
 * @param {any} node The selected node (its ``data_context`` is edited).
 * @param {{onStructureChange?: () => void}} [options]
 *   ``onStructureChange`` redraws the rest of the panel when the data the
 *   element offers changes (its Insert data menus).
 */
export function renderDataContextEditor(panel, node, options = {}) {
  const section = document.createElement("div");
  section.className = "property-section data-context-editor";
  fill(section, node, options);
  panel.appendChild(section);
}

/**
 * Draw the editor's content into ``section`` (again after a type change).
 *
 * @param {HTMLElement} section
 * @param {any} node
 * @param {{onStructureChange?: () => void}} options
 */
function fill(section, node, options) {
  const redraw = () => {
    fill(section, node, options);
    options.onStructureChange?.();
  };

  const heading = document.createElement("h3");
  heading.textContent = "Data Context";
  section.replaceChildren(heading);

  // Type
  const typeInput = document.createElement("select");
  typeInput.setAttribute("aria-label", "Data context type");
  for (const [value, label] of dataContextTypes) {
    typeInput.appendChild(
      new Option(
        label,
        value,
        false,
        (node.data_context?.type ?? "None") === value,
      ),
    );
  }
  typeInput.addEventListener("change", () => {
    const type = typeInput.value;
    if (type === "None") {
      node.data_context = null;
    } else {
      const previous = node.data_context;
      node.data_context = {
        type,
        // A source means something else for another type.
        source:
          previous?.type === type
            ? previous.source
            : type === "Search"
              ? SEARCH_SOURCE
              : "",
        context: previous?.context ?? "",
        query: previous?.query ?? {},
      };
    }
    updateDataContext(node, true);
    redraw();
  });
  section.appendChild(field("Type", typeInput));

  const context = node.data_context;
  if (!context) {
    return;
  }

  // Source, to suit the type.
  section.appendChild(field("Source", sourceControl(node, redraw)));

  // Context name
  const nameInput = document.createElement("input");
  nameInput.type = "text";
  nameInput.value = context.context ?? "";
  nameInput.placeholder = "e.g. post";
  nameInput.spellcheck = false;
  nameInput.setAttribute("aria-label", "Context name");
  nameInput.addEventListener("input", () => {
    node.data_context.context = nameInput.value.trim();
    updateDataContext(node);
  });
  nameInput.addEventListener("change", () => options.onStructureChange?.());
  const nameField = field("Context", nameInput);
  if (!String(context.context ?? "").trim()) {
    const hint = document.createElement("small");
    hint.className = "property-hint";
    hint.textContent =
      "Name the data to use it in this element: --name.field--.";
    nameField.appendChild(hint);
  }
  section.appendChild(nameField);

  // Query
  const fields =
    context.type === "Internal"
      ? sourceFields(window.MCMS_EDITOR.dataMapping, context.source)
      : contextRecordFields(node);
  const queryField = document.createElement("fieldset");
  new QueryEditor(queryField, {
    value: context.query ?? {},
    fields,
    lookupFields:
      context.type === "Internal"
        ? lookupFields(window.MCMS_EDITOR.dataMapping, context.source)
        : fields,
    defaultKey: context.context || "items",
    attachDataPicker: (container, input) =>
      attachDataPicker(container, input, node.id),
    onChange: (query, immediate) => {
      node.data_context.query = query;
      updateDataContext(node, immediate);
      if (immediate) {
        // Pagination changes what children can read (items, pagination…).
        options.onStructureChange?.();
      }
    },
  });
  section.appendChild(queryField);
}

/**
 * The source input for the context's type.
 *
 * @param {any} node
 * @param {() => void} redraw
 * @returns {HTMLElement}
 */
function sourceControl(node, redraw) {
  const context = node.data_context;
  const type = context.type;

  if (type === "Internal") {
    const select = document.createElement("select");
    select.setAttribute("aria-label", "Data source");
    select.appendChild(
      new Option("Choose a source…", "", false, !context.source),
    );
    for (const name of Object.keys(
      window.MCMS_EDITOR.dataMapping ?? {},
    ).sort()) {
      select.appendChild(
        new Option(name, name, false, name === context.source),
      );
    }
    if (
      context.source &&
      !(context.source in (window.MCMS_EDITOR.dataMapping ?? {}))
    ) {
      select.appendChild(
        new Option(
          `${context.source} (not registered)`,
          context.source,
          false,
          true,
        ),
      );
    }
    select.addEventListener("change", () => {
      node.data_context.source = select.value;
      // A name to start with, so the data can be used at once.
      if (select.value && !String(node.data_context.context ?? "").trim()) {
        node.data_context.context = select.value;
      }
      updateDataContext(node, true);
      redraw();
    });
    return select;
  }

  if (type === "Context") {
    const wrapper = document.createElement("div");
    wrapper.className = "data-context-source";
    const choices = contextSourceChoices(
      describeContexts(
        node.id,
        window.MCMS_EDITOR.nodes,
        window.MCMS_EDITOR.parentMapping,
        window.MCMS_EDITOR.dataMapping ?? {},
        { includeSelf: false },
      ),
    );
    const known = choices.some(([value]) => value === context.source);

    const select = document.createElement("select");
    select.setAttribute("aria-label", "Data source");
    select.appendChild(
      new Option(
        choices.length ? "Choose data from a parent…" : "No parent loads data",
        "",
        false,
        !context.source,
      ),
    );
    for (const [value, label] of choices) {
      select.appendChild(
        new Option(label, value, false, value === context.source),
      );
    }
    select.appendChild(
      new Option(
        "Other expression…",
        OTHER,
        false,
        Boolean(context.source) && !known,
      ),
    );

    const other = document.createElement("input");
    other.type = "text";
    other.placeholder = "--name.field--";
    other.value = known ? "" : (context.source ?? "");
    other.hidden = known || !context.source;
    other.setAttribute("aria-label", "Source expression");
    other.addEventListener("input", () => {
      node.data_context.source = other.value.trim();
      updateDataContext(node);
    });
    other.addEventListener("change", redraw);

    select.addEventListener("change", () => {
      if (select.value === OTHER) {
        other.hidden = false;
        other.focus();
        return;
      }
      node.data_context.source = select.value;
      updateDataContext(node, true);
      redraw();
    });
    wrapper.append(select, other);
    return wrapper;
  }

  // Json (a file path) and Search (the search words, an expression).
  const input = document.createElement("input");
  input.type = "text";
  input.value = context.source ?? "";
  input.placeholder = type === "Json" ? "site/data/team.json" : SEARCH_SOURCE;
  input.spellcheck = false;
  input.setAttribute("aria-label", "Data source");
  input.addEventListener("input", () => {
    node.data_context.source = input.value.trim();
    updateDataContext(node);
  });
  if (type === "Search") {
    const wrapper = document.createElement("div");
    wrapper.appendChild(input);
    attachDataPicker(wrapper, input, node.id);
    return wrapper;
  }
  return input;
}

/**
 * The record fields a non-database context's query can use: those of the
 * records it reads, when known (a Context source over a database source).
 *
 * @param {any} node
 * @returns {string[] | null}
 */
function contextRecordFields(node) {
  const own = describeContexts(
    node.id,
    window.MCMS_EDITOR.nodes,
    window.MCMS_EDITOR.parentMapping,
    window.MCMS_EDITOR.dataMapping ?? {},
  ).find((info) => info.nodeId === node.id);
  return own?.recordFields ?? null;
}

/**
 * A labelled property field.
 *
 * @param {string} text
 * @param {HTMLElement} control
 * @returns {HTMLElement}
 */
function field(text, control) {
  const wrapper = document.createElement("div");
  wrapper.className = "property-field";
  const label = document.createElement("label");
  label.textContent = text;
  wrapper.append(label, control);
  return wrapper;
}

/**
 * Save the node's data context: at once (``immediate``) or after typing
 * stops.
 *
 * @param {any} node
 * @param {boolean} [immediate]
 */
export function updateDataContext(node, immediate = false) {
  if (immediate) {
    performTreeOperation({
      operation: "update_node",
      nodeId: node.id,
      nodeValues: node.values,
      dataContext: node.data_context,
      style: node.style ?? null,
    });
  } else {
    scheduleNodeUpdate(
      node.id,
      node.values,
      node.data_context,
      node.style,
      1000,
    );
  }
}
