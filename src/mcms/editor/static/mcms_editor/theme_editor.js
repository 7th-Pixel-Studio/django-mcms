/**
 * MCMS Theme Editor
 *
 * The theme editor deliberately keeps the edited theme in browser memory.
 * Changes are compiled for the iframe preview, but nothing is persisted until
 * the user explicitly clicks Save.
 *
 * Expected template data:
 *
 *   #mcms-theme
 *       Serialized Theme object.
 *
 *   #mcms-editor-html
 *       HTML used by the preview canvas.
 *
 *   #mcms-editor-theme
 *       Initially compiled theme CSS.
 *
 *   #mcms-theme-preview
 *       URL used to compile a theme for preview.
 *
 *   #mcms-theme-save
 *       URL used to persist the theme.
 *
 * The preview and save URLs may also be supplied through:
 *
 *   window.MCMS_THEME_EDITOR.previewUrl
 *   window.MCMS_THEME_EDITOR.saveUrl
 *
 * The serialized Theme remains the source of truth for the editor. The
 * backend remains the source of truth for CSS compilation and persistence.
 */

let selectedThemeItem = null;
let selectedThemeItemType = null;
let previewTimers = new Map();
let isDirty = false;
let canvasDocument = null;
let activeThemeModal = null;

const iframe = document.getElementById("mcms-editor-canvas");
const saveButton = document.getElementById("action-save");
const searchButton = document.getElementById("theme-search");
const viewportButtons = document.querySelectorAll("[data-viewport]");

const theme = JSON.parse(document.getElementById("mcms-theme").textContent);

const html = JSON.parse(
  document.getElementById("mcms-editor-html").textContent,
);

const initialThemeCSS = JSON.parse(
  document.getElementById("mcms-editor-theme").textContent,
);
const themeId = JSON.parse(
  document.getElementById("mcms-theme-id").textContent,
);

const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

const previewUrlElement = document.getElementById("mcms-theme-preview");
const saveUrlElement = document.getElementById("mcms-theme-save");

const previewUrl = previewUrlElement
  ? JSON.parse(previewUrlElement.textContent)
  : window.MCMS_THEME_EDITOR?.previewUrl;

const saveUrl = saveUrlElement
  ? JSON.parse(saveUrlElement.textContent)
  : window.MCMS_THEME_EDITOR?.saveUrl;

window.MCMS_THEME_EDITOR = {
  theme,
  selectedItem: null,
  isDirty: false,
  previewUrl,
  saveUrl,
  themeId,
};

/* --------------------------------------------------------------------------
 * Initialization
 * -------------------------------------------------------------------------- */

setViewport("desktop");
renderThemeTree();
renderCanvas(html, initialThemeCSS);
initializeCanvas();

if (saveButton) {
  // saveButton.disabled = true;
  saveButton.addEventListener("click", saveTheme);
}

if (searchButton) {
  searchButton.addEventListener("input", (e) => {
    const searchTerm = e.target.value.toLowerCase();
    const items = document.querySelectorAll(".render-tree-node");
    items.forEach((item) => {
      if (
        item.dataset.identifier &&
        !item.dataset.identifier?.toLowerCase().includes(searchTerm)
      ) {
        item.style.display = "none";
      } else {
        item.style.display = "block";
      }
    });
  });
}

/* --------------------------------------------------------------------------
 * Theme navigation
 * -------------------------------------------------------------------------- */

function renderThemeTree() {
  const container = document.querySelector(".theme-tree");

  if (!container) {
    return;
  }

  container.innerHTML = "";

  const root = createThemeTreeItem("Theme", "theme");
  container.appendChild(root);

  // root.appendChild(createThemeTreeItem("General", "general"));

  root.appendChild(
    createThemeTreeBranch(
      "Breakpoints",
      "breakpoints",
      Object.keys(theme.breakpoints ?? {}),
    ),
  );

  root.appendChild(
    createThemeTreeBranch(
      "Tokens",
      "tokens",
      Object.keys(theme.tokens ?? {}),
      true,
    ),
  );

  const themeTokenDatalist = document.getElementById("theme-tokens");
  Object.keys(theme.tokens ?? {}).forEach((tokenIdentifier) => {
    const token = getRegistryItem(theme.tokens, tokenIdentifier);
    Object.entries(token).forEach(([key, valueType]) => {
      const split_key = key.replaceAll(".", "-");
      const full_identifier = `var(--${tokenIdentifier}-${split_key})`;
      const option = document.createElement("option");
      option.value = full_identifier;
      themeTokenDatalist.appendChild(option);
    });
  });

  const tknBtnDiv = document.createElement("div");
  tknBtnDiv.className = "render-tree-node-row";

  const addTokenButton = document.createElement("button");
  addTokenButton.type = "button";
  addTokenButton.textContent = "Add Token";
  addTokenButton.className = "add-property";
  addTokenButton.addEventListener("click", openCreateTokenModal);

  tknBtnDiv.appendChild(addTokenButton);
  root.appendChild(tknBtnDiv);

  root.appendChild(
    createThemeTreeBranch("Styles", "styles", Object.keys(theme.styles ?? {})),
  );

  const StyleBtnDiv = document.createElement("div");
  StyleBtnDiv.className = "render-tree-node-row";

  const addStyleButton = document.createElement("button");
  addStyleButton.type = "button";
  addStyleButton.textContent = "Add Style";
  addStyleButton.className = "add-property";
  addStyleButton.addEventListener("click", openCreateStyleModal);

  StyleBtnDiv.appendChild(addStyleButton);
  root.appendChild(StyleBtnDiv);
}

function createThemeTreeItem(label, type, identifier = null) {
  const wrapper = document.createElement("div");
  wrapper.className = "render-tree-node";
  wrapper.dataset.itemType = type;
  wrapper.style.display = "block";

  if (identifier !== null) {
    wrapper.dataset.identifier = identifier;
  }

  const row = document.createElement("div");
  row.className = "render-tree-node-row";

  const button = document.createElement("button");
  button.type = "button";
  button.className = "render-tree-node-label";
  button.textContent = label;

  button.addEventListener("click", () => {
    selectThemeItem(type, identifier);
  });

  row.appendChild(button);
  wrapper.appendChild(row);

  return wrapper;
}

function createThemeTreeBranch(
  label,
  type,
  identifiers,
  groupDottedIdentifiers = false,
) {
  identifiers = identifiers.sort((a, b) => a.localeCompare(b));
  const branch = createThemeTreeItem(label, type);

  const children = document.createElement("div");
  children.className = "render-tree-children";

  if (groupDottedIdentifiers) {
    renderGroupedIdentifiers(children, identifiers, type);
  } else {
    identifiers.forEach((identifier) => {
      children.appendChild(
        createThemeTreeItem(getIdentifierLabel(identifier), type, identifier),
      );
    });
  }

  branch.appendChild(children);

  const row = branch.querySelector(":scope > .render-tree-node-row");

  const toggle = document.createElement("button");
  toggle.type = "button";
  toggle.className = "render-tree-toggle";
  toggle.textContent = identifiers.length ? "▾" : "";
  toggle.disabled = identifiers.length === 0;

  toggle.addEventListener("click", (event) => {
    event.stopPropagation();

    const collapsed = children.hidden;
    children.hidden = !collapsed;
    toggle.textContent = collapsed ? "▾" : "▸";
  });

  row.prepend(toggle);

  return branch;
}

function renderGroupedIdentifiers(container, identifiers, type) {
  const groups = {};

  identifiers.forEach((identifier) => {
    const parts = identifier.split(".");

    if (parts.length === 1) {
      if (!groups[""]) {
        groups[""] = [];
      }

      groups[""].push(identifier);
      return;
    }

    const group = parts.shift();

    if (!groups[group]) {
      groups[group] = [];
    }

    groups[group].push({
      identifier,
      label: parts.join("."),
    });
  });

  Object.entries(groups).forEach(([group, entries]) => {
    if (!group) {
      entries.forEach((identifier) => {
        container.appendChild(
          createThemeTreeItem(getIdentifierLabel(identifier), type, identifier),
        );
      });

      return;
    }

    const groupWrapper = document.createElement("div");
    groupWrapper.className = "render-tree-node";

    const row = document.createElement("div");
    row.className = "render-tree-node-row";

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "render-tree-toggle";
    toggle.textContent = "▾";

    const label = document.createElement("button");
    label.type = "button";
    label.className = "render-tree-node-label";
    label.textContent = group;

    const children = document.createElement("div");
    children.className = "render-tree-children";

    toggle.addEventListener("click", (event) => {
      event.stopPropagation();

      const collapsed = children.hidden;
      children.hidden = !collapsed;
      toggle.textContent = collapsed ? "▾" : "▸";
    });

    row.append(toggle, label);

    entries.forEach((entry) => {
      children.appendChild(
        createThemeTreeItem(entry.label, type, entry.identifier),
      );
    });

    groupWrapper.append(row, children);
    container.appendChild(groupWrapper);
  });
}

function getIdentifierLabel(identifier) {
  if (!identifier) {
    return "";
  }

  const parts = identifier.split(".");
  return parts[parts.length - 1];
}

function selectThemeItem(type, identifier) {
  selectedThemeItemType = type;
  selectedThemeItem = identifier;

  window.MCMS_THEME_EDITOR.selectedItem = {
    type,
    identifier,
  };

  updateThemeTreeSelection();
  displayThemeItemProperties(type, identifier);
}

function updateThemeTreeSelection() {
  document.querySelectorAll(".render-tree-node").forEach((item) => {
    item.classList.toggle(
      "is-selected",
      item.dataset.itemType === selectedThemeItemType &&
        item.dataset.identifier === (selectedThemeItem ?? ""),
    );
  });
}

/* --------------------------------------------------------------------------
 * Properties
 * -------------------------------------------------------------------------- */

function displayThemeItemProperties(type, identifier) {
  const panel = document.querySelector(".properties-panel");

  if (!panel) {
    return;
  }

  panel.innerHTML = "";

  const section = document.createElement("div");
  section.className = "property-section theme-property-editor";

  const heading = document.createElement("h3");
  heading.textContent = getPropertyHeading(type, identifier);

  section.appendChild(heading);

  if (type === "general") {
    renderGeneralProperties(section);
  } else if (type === "breakpoints") {
    renderBreakpointProperties(section, identifier);
  } else if (type === "tokens") {
    renderTokenProperties(section, identifier);
  } else if (type === "styles") {
    renderStyleProperties(section, identifier);
  }

  panel.appendChild(section);
}

function getPropertyHeading(type, identifier) {
  if (type === "general") {
    return "General";
  }

  if (!identifier) {
    return type;
  }

  return identifier;
}

function renderGeneralProperties(panel) {
  renderTextProperty(panel, "Name", "name", theme.name);

  renderTextProperty(
    panel,
    "Description",
    "description",
    theme.description,
    true,
  );

  renderTextProperty(panel, "Version", "version", theme.version);

  renderTextProperty(panel, "Author", "author", theme.author);

  renderTextProperty(
    panel,
    "Identifier",
    "identifier",
    theme.identifier,
    false,
    true,
  );
}

function renderBreakpointProperties(panel, identifier) {
  const breakpoint = getRegistryItem(theme.breakpoints, identifier);

  if (breakpoint === undefined) {
    renderEmptyProperty(panel, "Breakpoint not found.");
    return;
  }

  let query = breakpoint.replace("(", " ").replace(")", " ").trim();
  let queryType = query.split(":")[0].trim();
  let breakpointValue = query.split(":")[1].trim();

  renderTextProperty(
    panel,
    "breakpoint [" + queryType + "]",
    identifier,
    breakpointValue,
    false,
    false,
    (updated) => {
      let updated_value = `(${queryType}: ${updated})`;
      theme.breakpoints[identifier] = updated_value;
      markThemeDirty();
      schedulePreviewCompilation(`breakpoint-${identifier}`, {
        section: "breakpoint",
        identifier: identifier,
        breakpoint: updated_value,
      });
    },
  );
}

function renderTokenProperties(panel, identifier) {
  const token = getRegistryItem(theme.tokens, identifier);

  if (token === undefined) {
    renderEmptyProperty(panel, "Token not found.");
    return;
  }

  /*
   * Token registries are normally serialized as either:
   *
   *   "color.primary": "#..."
   *
   * or:
   *
   *   "color.primary": {"identifier": "...", "value": "..."}
   *
   * Supporting both keeps the editor coupled to the existing serializer
   * rather than introducing a second theme representation.
   */
  Object.entries(token).forEach(([key, valueType]) => {
    const full_identifier = `${identifier}.${key}`;

    const fieldset = document.createElement("fieldset");
    fieldset.classList.add("property-field-set");
    const legend = document.createElement("legend");
    legend.textContent = key;

    fieldset.appendChild(legend);

    const field = document.createElement("div");
    field.className = "property-field";

    const label = document.createElement("label");
    label.textContent = "type";

    const select = document.createElement("select");

    const types = [
      "string",
      "color",
      "number",
      "integer",
      "length",
      "duration",
      "shadow",
    ];

    types.forEach((type) => {
      option = document.createElement("option");
      option.value = type;
      option.textContent = type;
      select.appendChild(option);
    });
    select.disabled = true;

    const colorSelector = document.createElement("input");
    colorSelector.type = "color";
    if (valueType.type == "color") {
      colorSelector.value = valueType.value;
      colorSelector.hidden = false;
      colorSelector.style.display = "block";
    } else {
      colorSelector.value = "#000000";
      colorSelector.hidden = true;
      colorSelector.style.display = "none";
    }
    colorSelector.addEventListener("change", (event) => {
      const value = event.target.value;

      markThemeDirty();
      schedulePreviewCompilation(`token-${full_identifier}`, {
        section: "token",
        identifier: full_identifier,
        token: {
          type: valueType.type,
          value: value,
        },
      });

      if (valueType.type == "color") {
        updateColorValues(value);
      }
    });
    colorSelector.className = "property-field";

    select.value = valueType.type ?? "string";
    select.addEventListener("input", (event) => {
      const type = event.target.value;

      if (type === "color") {
        colorSelector.hidden = false;
        colorSelector.style.display = "block";
      } else {
        colorSelector.hidden = true;
        colorSelector.style.display = "none";
      }

      markThemeDirty();
      schedulePreviewCompilation(`token-${full_identifier}`, {
        section: "token",
        identifier: full_identifier,
        token: {
          type: type,
          value: valueType.value,
        },
      });
      if (valueType.type == "color") {
        updateColorValues(value);
      }
    });

    field.append(label, select);
    fieldset.appendChild(field);
    fieldset.appendChild(colorSelector);
    const fieldInput = renderTextProperty(
      fieldset,
      "value",
      "value",
      valueType.value,
      false,
      false,
      (value) => {
        markThemeDirty();
        schedulePreviewCompilation(`token-${full_identifier}`, {
          section: "token",
          identifier: full_identifier,
          token: {
            type: valueType.type,
            value: value,
          },
        });
        if (valueType.type == "color") {
          updateColorValues(value);
        }
      },
    );

    function updateColorValues(value) {
      fieldInput.value = value;
      colorSelector.value = value;
    }

    panel.appendChild(fieldset);

    return;
  });
}

function renderStyleProperties(panel, identifier) {
  const style = getRegistryItem(theme.styles, identifier);

  if (style === undefined) {
    renderEmptyProperty(panel, "Style not found.");
    return;
  }

  if (!style || typeof style !== "object") {
    renderTextProperty(
      panel,
      "Value",
      "value",
      style,
      false,
      false,
      (value) => {
        theme.styles[identifier] = value;
        markThemeDirty();
        schedulePreviewCompilation(`style-${identifier}`, {
          section: "style",
          identifier: identifier,
          style: {
            identifier: identifier,
            value: value,
          },
        });
      },
    );

    return;
  }

  renderObjectProperties(panel, style, (updated) => {
    theme.styles[identifier] = updated;
    markThemeDirty();
    schedulePreviewCompilation(`style-${identifier}`, {
      section: "style",
      identifier: identifier,
      style: updated,
    });
  });

  const addButton = document.createElement("button");
  addButton.type = "button";
  addButton.textContent = "Add Property";
  addButton.addEventListener("click", () => {
    openAddStylePropertyModal(identifier);
  });

  panel.appendChild(addButton);
}

function renderObjectProperties(panel, object, onChange) {
  Object.entries(object).forEach(([name, value]) => {
    if (name === "identifier") {
      renderTextProperty(
        panel,
        formatPropertyName(name),
        name,
        value,
        false,
        true,
      );
      return;
    }

    if (value !== null && typeof value === "object" && !Array.isArray(value)) {
      const subsection = document.createElement("div");
      subsection.className = "property-subsection";

      const heading = document.createElement("h4");
      heading.textContent = formatPropertyName(name);

      subsection.appendChild(heading);

      renderObjectProperties(subsection, value, (updated) => {
        object[name] = updated;
        onChange(object);
      });

      panel.appendChild(subsection);
      return;
    }

    if (Array.isArray(value)) {
      renderTextProperty(
        panel,
        formatPropertyName(name),
        name,
        value.join(", "),
        false,
        false,
        (newValue) => {
          object[name] = newValue
            .split(",")
            .map((item) => item.trim())
            .filter(Boolean);

          onChange(object);
        },
      );

      return;
    }

    renderTextProperty(
      panel,
      formatPropertyName(name),
      name,
      value,
      false,
      false,
      (newValue) => {
        object[name] = coerceValue(newValue, value);
        onChange(object);
      },
    );
  });
}

function renderTextProperty(
  panel,
  labelText,
  propertyName,
  value,
  longText = false,
  readOnly = false,
  onChange = null,
) {
  const field = document.createElement("div");
  field.className = "property-field";

  const label = document.createElement("label");
  label.textContent = labelText;

  const input = longText
    ? document.createElement("textarea")
    : document.createElement("input");

  if (!longText) {
    input.type = "text";
    input.setAttribute("list", "theme-tokens");
  }

  input.value = value ?? "";
  input.readOnly = readOnly;
  input.disabled = readOnly;

  if (onChange) {
    input.addEventListener("input", () => {
      onChange(input.value);
    });
  }

  field.append(label, input);
  panel.appendChild(field);

  return input;
}

function renderEmptyProperty(panel, message) {
  const messageElement = document.createElement("p");
  messageElement.textContent = message;
  panel.appendChild(messageElement);
}

function formatPropertyName(name) {
  return name
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function coerceValue(value, originalValue) {
  if (typeof originalValue === "boolean") {
    return value === "true";
  }

  if (typeof originalValue === "number") {
    const number = Number(value);

    return Number.isNaN(number) ? originalValue : number;
  }

  return value;
}

function getRegistryItem(registry, identifier) {
  if (!registry) {
    return undefined;
  }

  /*
   * The JSON serializer may expose a registry either directly as an object
   * keyed by identifier or as an object containing an "items" mapping.
   */
  if (Object.prototype.hasOwnProperty.call(registry, identifier)) {
    return registry[identifier];
  }

  if (
    registry.items &&
    Object.prototype.hasOwnProperty.call(registry.items, identifier)
  ) {
    return registry.items[identifier];
  }

  return undefined;
}

/* --------------------------------------------------------------------------
 * Dirty state
 * -------------------------------------------------------------------------- */

function markThemeDirty() {
  isDirty = true;
  window.MCMS_THEME_EDITOR.isDirty = true;

  if (saveButton) {
    saveButton.disabled = false;
  }

  updateThemeTitle();
}

function clearThemeDirty() {
  isDirty = false;
  window.MCMS_THEME_EDITOR.isDirty = false;

  if (saveButton) {
    // saveButton.disabled = true;
  }

  updateThemeTitle();
}

function updateThemeTitle() {
  const brand = document.querySelector(".editor-brand span");

  if (!brand) {
    return;
  }

  const title = brand.textContent.replace(/\s*\*$/, "");

  brand.textContent = isDirty ? `${title} *` : title;
}

/* --------------------------------------------------------------------------
 * Theme preview
 * -------------------------------------------------------------------------- */

function renderCanvas(documentHTML, css) {
  if (!iframe) {
    return;
  }

  iframe.srcdoc = `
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

function initializeCanvas() {
  if (!iframe) {
    return;
  }

  iframe.addEventListener("load", () => {
    canvasDocument = iframe.contentDocument;

    const canvas = canvasDocument.querySelector(".canvas-iframe");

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

function replaceCanvasThemeCSS(css) {
  if (!canvasDocument) {
    return;
  }

  let style = canvasDocument.getElementById("mcms-editor-theme");

  if (!style) {
    style = canvasDocument.createElement("style");
    style.id = "mcms-editor-theme";
    canvasDocument.head.appendChild(style);
  }

  style.textContent = css;
}

function schedulePreviewCompilation(identifier, operation, waitTime = 500) {
  if (previewTimers) {
    clearTimeout(previewTimers.get(identifier));
  }

  const timer = setTimeout(() => {
    previewTimers.delete(identifier);
    compileThemePreview(operation);
  }, waitTime);

  previewTimers.set(identifier, timer);
}

async function compileThemePreview(operation) {
  if (!previewUrl) {
    console.warn("MCMS theme preview URL is not configured.");
    return;
  }

  operation["theme"] = window.MCMS_THEME_EDITOR.theme;

  try {
    const response = await fetch(
      `${previewUrl}${window.MCMS_THEME_EDITOR.themeId}/`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify(operation),
      },
    );

    const data = await response.json();

    if (data.events) {
      window.MCMSEventConsole?.addEvents(data.events);
    }

    if (!response.ok) {
      throw new Error(data.error || "Theme preview compilation failed.");
    }

    window.MCMS_THEME_EDITOR.theme = data.theme;
    replaceCanvasThemeCSS(data.css ?? "");
  } catch (error) {
    console.error("Theme preview compilation failed:", error);
  }
}

/* --------------------------------------------------------------------------
 * Persistence
 * -------------------------------------------------------------------------- */

async function saveTheme() {
  if (!isDirty) {
    return;
  }

  if (saveButton) {
    // saveButton.disabled = true;
  }

  // try {
  const response = await fetch(
    `${previewUrl}${window.MCMS_THEME_EDITOR.themeId}/`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
      },
      body: JSON.stringify({
        section: "save",
        id: themeId,
        theme: window.MCMS_THEME_EDITOR.theme,
      }),
    },
  );

  const data = await response.json();

  if (data.events) {
    window.MCMSEventConsole?.addEvents(data.events);
  }

  if (!response.ok) {
    throw new Error(data.error || "Theme save failed.");
  }

  clearThemeDirty();
  // } catch (error) {
  //   console.error("Theme save failed:", error);

  //   if (saveButton) {
  //     saveButton.disabled = false;
  //   }
  // }
}

/* --------------------------------------------------------------------------
 * Viewport
 * -------------------------------------------------------------------------- */

function setViewport(viewport) {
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
    button.classList.toggle("is-active", button.dataset.viewport === viewport);
  });
}

viewportButtons.forEach((button) => {
  button.addEventListener("click", () => {
    setViewport(button.dataset.viewport);
  });
});

/* --------------------------------------------------------------------------
 * Unsaved changes
 * -------------------------------------------------------------------------- */

window.addEventListener("beforeunload", (event) => {
  if (!isDirty) {
    return;
  }

  event.preventDefault();
  event.returnValue = "";
});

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
function openThemeModal({ title, content, confirmLabel, onConfirm }) {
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

  activeThemeModal = modal;

  document.addEventListener("keydown", handleThemeModalKeydown);

  return modal;
}

/**
 * Closes the currently active theme modal.
 */
function closeThemeModal() {
  if (!activeThemeModal) {
    return;
  }

  activeThemeModal.remove();
  activeThemeModal = null;

  document.removeEventListener("keydown", handleThemeModalKeydown);
}

/**
 * Handles keyboard interaction with the active modal.
 *
 * Escape closes the modal.
 *
 * @param {KeyboardEvent} event
 */
function handleThemeModalKeydown(event) {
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
function createThemeModalField(labelText, input) {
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
function showThemeModalFieldError(field, message) {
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
function clearThemeModalFieldError(field) {
  const error = field.querySelector(".mcms-theme-modal-field-error");

  if (error) {
    error.remove();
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
function openAddStylePropertyModal(styleIdentifier) {
  const style = getRegistryItem(theme.styles, styleIdentifier);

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
    if (event.target.value == "responsive") {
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
  valueInput.placeholder = "var(--color-primary)";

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
            responsiveType,
            "Responsive type is required.",
          );
          propertyInput.focus();
          return false;
        }
        if (!responsiveCategory) {
          showThemeModalFieldError(
            responsiveCategory,
            "Responsive type is required.",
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

      markThemeDirty();
      renderThemeTree();
      selectThemeItem("styles", styleIdentifier);
      schedulePreviewCompilation(styleIdentifier, {
        section: "style",
        identifier: styleIdentifier,
        style: style,
      });

      return true;
    },
  });

  propertyInput.focus();
}

/**
 * Validates a style property identifier.
 *
 * Style property identifiers are deliberately kept as simple identifiers
 * because they ultimately represent CSS-related theme properties.
 *
 * @param {string} identifier
 * @returns {boolean}
 */
function isValidThemePropertyIdentifier(identifier) {
  return /^[a-zA-Z_][a-zA-Z0-9_-]*$/.test(identifier);
}

/* --------------------------------------------------------------------------
 * Create token modal
 * -------------------------------------------------------------------------- */

/**
 * Token types currently supported by the theme editor.
 */
const THEME_TOKEN_TYPES = {
  COLOR: "color",
  LENGTH: "length",
  DURATION: "duration",
  SHADOW: "shadow",
  STRING: "string",
};

/**
 * Opens the modal used to create a new theme token.
 */
function openCreateTokenModal() {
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

      if (Object.prototype.hasOwnProperty.call(theme.tokens, identifier)) {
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
      const property = splitIdentifier.slice(1).join(".");

      theme.tokens[category][property] = {
        type: typeSelect.value,
        value: value.value,
      };

      markThemeDirty();
      renderThemeTree();
      selectThemeItem("tokens", category);
      schedulePreviewCompilation(identifier, {
        section: "token_add",
        identifier: identifier,
        token: {
          type: typeSelect.value,
          value: value.value,
        },
      });

      return true;
    },
  });

  identifierInput.focus();
}

function openCreateStyleModal() {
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

      theme.styles[identifier] = {};

      markThemeDirty();
      renderThemeTree();
      selectThemeItem("styles", identifier);
      schedulePreviewCompilation(identifier, {
        section: "style_add",
        identifier: identifier,
        style: {},
      });

      return true;
    },
  });

  identifierInput.focus();
}

/**
 * Validates a token identifier.
 *
 * Examples of valid identifiers:
 *
 *   color.primary
 *   color.primary.hover
 *   spacing.medium
 *   typography.heading.large
 *
 * @param {string} identifier
 * @returns {boolean}
 */
function isValidThemeTokenIdentifier(identifier) {
  return /^[a-zA-Z_][a-zA-Z0-9_-]*(\.[a-zA-Z_][a-zA-Z0-9_-]*)*$/.test(
    identifier,
  );
}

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
function createThemeTokenValueEditor(type) {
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
function createColorTokenEditor() {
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

/**
 * Normalizes an opaque hexadecimal color.
 *
 * @param {string} value
 * @returns {string|null}
 */
function normalizeColorValue(value) {
  if (typeof value !== "string") {
    return null;
  }

  const normalized = value.trim();

  if (/^#[0-9a-fA-F]{6}$/.test(normalized)) {
    return normalized.toLowerCase();
  }

  if (/^[0-9a-fA-F]{6}$/.test(normalized)) {
    return `#${normalized.toLowerCase()}`;
  }

  return null;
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
function createLengthTokenEditor() {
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
function createDurationTokenEditor() {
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
function createNumericUnitTokenEditor(labelText, units) {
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
function createTextTokenEditor(labelText, placeholder, longText) {
  const field = document.createElement("div");
  field.className = "mcms-theme-modal-field";

  const label = document.createElement("label");
  label.textContent = labelText;

  const input = longText
    ? document.createElement("textarea")
    : document.createElement("input");

  if (!longText) {
    input.type = "text";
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
