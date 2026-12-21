// @ts-check
/**
 * The Properties panel for the selected breakpoint, token or style.
 *
 * @module
 */

import { byName } from "../core/search.js";
import { coerceValue, formatPropertyName } from "../core/values.js";
import { addPanelSearch, markSearchable } from "../shared/panel_search.js";
import { currentTheme } from "./context.js";
import { openAddStylePropertyModal } from "./create.js";
import { markThemeDirty } from "./dirty.js";
import {
  renderAnimationProperties,
  renderEffectProperties,
  renderStyleEffects,
} from "./motion.js";
import { schedulePreviewCompilation } from "./preview.js";

/* --------------------------------------------------------------------------
 * Properties
 * -------------------------------------------------------------------------- */

/**
 * What is typed in the panel's search, kept while items of the same type
 * are selected (another token group, another style).
 */
const search = { type: "", text: "" };

/** Search field placeholders, by item type. */
const SEARCH_PLACEHOLDERS = {
  tokens: "Search tokens…",
  styles: "Search style properties…",
  breakpoints: "Search breakpoints…",
  animations: "Search keyframes…",
  effects: "Search effect properties…",
  general: "Search fields…",
};

export function displayThemeItemProperties(type, identifier) {
  const panel = /** @type {HTMLElement | null} */ (
    document.querySelector(".properties-panel")
  );

  if (!panel) {
    return;
  }

  panel.innerHTML = "";
  if (search.type !== type) {
    search.type = type;
    search.text = "";
  }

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
  } else if (type === "animations") {
    renderAnimationProperties(section, identifier, () =>
      displayThemeItemProperties(type, identifier),
    );
  } else if (type === "effects") {
    renderEffectProperties(section, identifier);
  }

  panel.appendChild(section);

  // Filters the item's own properties (token names, style properties), not
  // their values or the groups they are in.
  addPanelSearch(panel, {
    value: search.text,
    placeholder: SEARCH_PLACEHOLDERS[type] ?? "Search properties…",
    onSearch: (text) => {
      search.text = text;
    },
  });
}

export function getPropertyHeading(type, identifier) {
  if (type === "general") {
    return "General";
  }

  if (!identifier) {
    return type;
  }

  return identifier;
}

export function renderGeneralProperties(panel) {
  const theme = currentTheme();
  const metadata = theme.metadata ?? theme;
  /** @type {[string, string, any, boolean, boolean][]} */
  const fields = [
    ["Author", "author", metadata.author, false, false],
    ["Description", "description", metadata.description, true, false],
    ["Identifier", "identifier", metadata.identifier, false, true],
    ["Name", "name", metadata.name, false, false],
    ["Version", "version", metadata.version, false, false],
  ];
  for (const [label, name, value, longText, readOnly] of fields) {
    const input = renderTextProperty(
      panel,
      label,
      name,
      value,
      longText,
      readOnly,
    );
    markSearchable(input.closest(".property-field"), label);
  }
}

export function renderBreakpointProperties(panel, identifier) {
  const breakpoint = getRegistryItem(currentTheme().breakpoints, identifier);

  if (breakpoint === undefined) {
    renderEmptyProperty(panel, "Breakpoint not found.");
    return;
  }

  let query = breakpoint.replace("(", " ").replace(")", " ").trim();
  let queryType = query.split(":")[0].trim();
  let breakpointValue = query.split(":")[1].trim();

  const breakpointInput = renderTextProperty(
    panel,
    "breakpoint [" + queryType + "]",
    identifier,
    breakpointValue,
    false,
    false,
    (updated) => {
      let updated_value = `(${queryType}: ${updated})`;
      markThemeDirty();
      schedulePreviewCompilation(`breakpoint-${identifier}`, {
        section: "breakpoint",
        identifier: identifier,
        breakpoint: updated_value,
      });
    },
  );
  markSearchable(
    breakpointInput.closest(".property-field"),
    `${identifier} ${queryType}`,
  );
}

export function renderTokenProperties(panel, identifier) {
  const token = getRegistryItem(currentTheme().tokens, identifier);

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
  // Alphabetical; the search filters by token name (``text-muted``).
  const entries = /** @type {[string, any][]} */ (Object.entries(token)).sort(
    ([a], [b]) => byName(a, b),
  );
  entries.forEach(([key, valueType]) => {
    const full_identifier = `${identifier}.${key}`;

    const fieldset = document.createElement("fieldset");
    fieldset.classList.add("property-field-set");
    markSearchable(fieldset, key);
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
      const option = document.createElement("option");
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
      const value = /** @type {HTMLInputElement} */ (event.target).value;
      fieldInput.classList.remove("is-invalid");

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
        // The picked colour (before C72 the old value was put back).
        updateColorValues(value);
      }
    });
    colorSelector.className = "property-field";

    select.value = valueType.type ?? "string";
    select.addEventListener("input", (event) => {
      const type = /** @type {HTMLInputElement} */ (event.target).value;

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
        updateColorValues(valueType.value);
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
        // A colour is sent only once it is one (#RGB, #RGBA, #RRGGBB,
        // #RRGGBBAA): half-typed values are outlined, not sent (C72).
        const invalid =
          valueType.type == "color" && !isThemeColor(value.trim());
        fieldInput.classList.toggle("is-invalid", invalid);
        if (invalid) {
          return;
        }
        value = value.trim();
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
      if (fieldInput.value.trim() !== value) {
        fieldInput.value = value;
      }
      // The native picker takes #rrggbb only.
      const opaque = /^#[0-9a-fA-F]{6}$/.test(value)
        ? value
        : expandShortColor(value);
      if (opaque) {
        colorSelector.value = opaque.toLowerCase();
      }
    }

    panel.appendChild(fieldset);

    return;
  });
}

/**
 * Whether ``value`` is a theme colour: #RGB, #RGBA, #RRGGBB or #RRGGBBAA
 * (``mcms.design.checker``).
 *
 * @param {string} value
 * @returns {boolean}
 */
export function isThemeColor(value) {
  return /^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$/.test(value);
}

/**
 * The #rrggbb form of a #rgb colour, or ``null``.
 *
 * @param {string} value
 * @returns {string | null}
 */
function expandShortColor(value) {
  const match = /^#([0-9a-fA-F])([0-9a-fA-F])([0-9a-fA-F])$/.exec(value);
  return match
    ? `#${match[1]}${match[1]}${match[2]}${match[2]}${match[3]}${match[3]}`
    : null;
}

export function renderStyleProperties(panel, identifier) {
  // The panel edits its own copy of the style; each change sends the whole
  // copy. The working copy changes only with the server's answer (C75).
  const stored = getRegistryItem(currentTheme().styles, identifier);
  const style =
    stored && typeof stored === "object" ? structuredClone(stored) : stored;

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

  const sendStyle = (updated) => {
    markThemeDirty();
    schedulePreviewCompilation(`style-${identifier}`, {
      section: "style",
      identifier: identifier,
      style: updated,
    });
  };
  // The style's effects are check boxes, not a list to type.
  renderStyleEffects(panel, style, sendStyle);
  renderObjectProperties(panel, style, sendStyle, ["effects"]);

  const addButton = document.createElement("button");
  addButton.type = "button";
  addButton.textContent = "Add Property";
  addButton.addEventListener("click", () => {
    openAddStylePropertyModal(identifier);
  });

  panel.appendChild(addButton);
}

export function renderObjectProperties(panel, object, onChange, skip = []) {
  // The identifier first, then alphabetical (only the order shown: the
  // stored order is kept). ``skip``: keys drawn elsewhere (kept as they are).
  const entries = Object.entries(object)
    .filter(([name]) => !skip.includes(name))
    .sort(([a], [b]) =>
      a === "identifier" ? -1 : b === "identifier" ? 1 : byName(a, b),
    );
  entries.forEach(([name, value]) => {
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
      // A group (properties, a state, a breakpoint): hidden by the search
      // when none of its properties matches.
      subsection.dataset.searchGroup = name;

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
      const listInput = renderTextProperty(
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
      markSearchable(listInput.closest(".property-field"), name);

      return;
    }

    const input = renderTextProperty(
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
    markSearchable(input.closest(".property-field"), name);
  });
}

export function renderTextProperty(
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
    /** @type {HTMLInputElement} */ (input).type = "text";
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

export function renderEmptyProperty(panel, message) {
  const messageElement = document.createElement("p");
  messageElement.textContent = message;
  panel.appendChild(messageElement);
}

export function getRegistryItem(registry, identifier) {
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

export { coerceValue, formatPropertyName };
