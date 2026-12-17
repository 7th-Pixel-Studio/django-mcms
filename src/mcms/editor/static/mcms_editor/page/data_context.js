// @ts-check
/**
 * The data context editor in the Properties panel.
 *
 * @module
 */

import { ObjectEditor } from "../widgets/object_editor.js";
import { dataContextTypes } from "./context.js";
import { performTreeOperation, scheduleNodeUpdate } from "./operations.js";

export function renderDataContextEditor(panel, node) {
  const section = document.createElement("div");
  section.className = "property-section data-context-editor";

  const heading = document.createElement("h3");
  heading.textContent = "Data Context";

  section.appendChild(heading);

  const dataContext = node.data_context;

  // Type
  const typeField = document.createElement("div");
  typeField.className = "property-field";

  const typeLabel = document.createElement("label");
  typeLabel.textContent = "Type";

  const typeInput = document.createElement("select");

  const dataContextDiv = document.createElement("div");
  dataContextDiv.className = "data-context-data-field";

  if (!dataContext) {
    dataContextDiv.classList.add("inactive");
  }

  dataContextTypes.forEach(([value, label]) => {
    const option = document.createElement("option");

    option.value = value;
    option.textContent = label;
    if (dataContext) {
      option.selected = dataContext.type === value;
    } else {
      option.selected = value === "None";
    }

    typeInput.appendChild(option);
  });

  typeInput.addEventListener("change", () => {
    let currDataContext = node.data_context;

    if (typeInput.value === "None") {
      node.data_context = null;
      dataContextDiv.classList.add("inactive");
      return updateDataContext(node, true);
    } else {
      dataContextDiv.classList.remove("inactive");
    }

    if (currDataContext !== null) {
      node.data_context = {
        type: typeInput.value,
        source: currDataContext.source,
        context: currDataContext.context,
        query: currDataContext.query,
      };
    } else {
      node.data_context = {
        type: typeInput.value,
        source: "",
        context: "",
        query: {},
      };
      return updateDataContext(node, true);
    }

    updateDataContext(node);
  });

  typeField.appendChild(typeLabel);
  typeField.appendChild(typeInput);
  section.appendChild(typeField);

  // Source
  const sourceField = document.createElement("div");
  sourceField.className = "property-field";

  const sourceLabel = document.createElement("label");
  sourceLabel.textContent = "Source";

  const sourceInput = document.createElement("input");
  sourceInput.type = "text";
  sourceInput.value = dataContext?.source ?? "";
  sourceInput.setAttribute("list", "mcms-data-sources");

  sourceInput.addEventListener("input", () => {
    dataContext.source = sourceInput.value;
    updateDataContext(node);
  });

  sourceField.appendChild(sourceLabel);
  sourceField.appendChild(sourceInput);
  dataContextDiv.appendChild(sourceField);

  // Context
  const contextField = document.createElement("div");
  contextField.className = "property-field";

  const contextLabel = document.createElement("label");
  contextLabel.textContent = "Context";

  const contextInput = document.createElement("input");
  contextInput.type = "text";
  contextInput.value = dataContext?.context ?? "";

  contextInput.addEventListener("input", () => {
    dataContext.context = contextInput.value;
    updateDataContext(node);
  });

  contextField.appendChild(contextLabel);
  contextField.appendChild(contextInput);
  dataContextDiv.appendChild(contextField);

  // Query
  let pagination = dataContext?.query?.pagination;
  const queryField = document.createElement("fieldset");

  if (pagination) {
    delete dataContext?.query["pagination"];
  }

  const queryEditor = new ObjectEditor(queryField, "Query", {
    value: dataContext?.query ?? {},
    onChange: (updatedValue, immediate = false) => {
      try {
        // ObjectEditor passes the object itself (before M5 it was parsed as
        // JSON text, which always failed, so query edits were never applied).
        dataContext.query = structuredClone(updatedValue);

        if (pagination) {
          dataContext.query["pagination"] = pagination;
        }

        queryField.classList.remove("is-invalid");
        updateDataContext(node, immediate);
      } catch {
        queryField.classList.add("is-invalid");
      }
    },
    onError: (error) => {
      console.error("Failed to update Query properties.", error);
    },
  });
  dataContextDiv.appendChild(queryField);

  // Pagination
  const paginationField = document.createElement("div");
  paginationField.className = "property-field";

  const paginationLabel = document.createElement("label");
  paginationLabel.textContent = "Pagination";

  const paginationInput = document.createElement("input");
  paginationInput.type = "checkbox";
  paginationInput.checked = pagination;

  paginationInput.addEventListener("change", (e) => {
    if (!(/** @type {HTMLInputElement} */ (e.target).checked)) {
      delete dataContext.query.pagination;
      updateDataContext(node, true);
      return;
    }

    dataContext.query.pagination = {
      key: "page",
      per_page: 10,
    };
    updateDataContext(node, true);
  });

  paginationField.appendChild(paginationLabel);
  paginationField.appendChild(paginationInput);
  dataContextDiv.appendChild(paginationField);

  if (paginationInput.checked) {
    let key = pagination?.key ?? "";
    let per_page = pagination?.per_page ?? 10;

    const paginationKeyField = document.createElement("div");
    paginationKeyField.className = "property-field";
    const paginationKeyLabel = document.createElement("label");
    paginationKeyLabel.textContent = "Key";

    const paginationKeyInput = document.createElement("input");
    paginationKeyInput.type = "text";
    paginationKeyInput.value = key;

    paginationKeyInput.addEventListener("input", () => {
      pagination.key = paginationKeyInput.value;
      dataContext.query = pagination;
      updateDataContext(node);
    });

    paginationKeyField.appendChild(paginationKeyLabel);
    paginationKeyField.appendChild(paginationKeyInput);
    dataContextDiv.appendChild(paginationKeyField);

    const paginationPerPageField = document.createElement("div");
    paginationPerPageField.className = "property-field";
    const paginationPerPageLabel = document.createElement("label");
    paginationPerPageLabel.textContent = "Per Page";

    const paginationPerPageInput = document.createElement("input");
    paginationPerPageInput.type = "number";
    paginationPerPageInput.value = per_page;

    paginationPerPageInput.addEventListener("input", () => {
      pagination.per_page = parseInt(paginationPerPageInput.value, 10);
      dataContext.query = pagination;
      updateDataContext(node);
    });

    paginationPerPageField.appendChild(paginationPerPageLabel);
    paginationPerPageField.appendChild(paginationPerPageInput);
    dataContextDiv.appendChild(paginationPerPageField);
  }

  section.appendChild(dataContextDiv);

  panel.appendChild(section);

  renderDataSourceSuggestions();
}

export function renderDataSourceSuggestions() {
  let datalist = document.getElementById("mcms-data-sources");

  if (!datalist) {
    datalist = document.createElement("datalist");
    datalist.id = "mcms-data-sources";
    document.body.appendChild(datalist);
  }

  datalist.innerHTML = "";

  Object.keys(window.MCMS_EDITOR.dataMapping).forEach((source) => {
    const option = document.createElement("option");
    option.value = source;

    datalist.appendChild(option);
  });
}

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
