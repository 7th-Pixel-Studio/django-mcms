/**
 * The style editor: an element's own style in three collapsible sections.
 *
 * - **Properties**: CSS properties of the element (`margin-top`).
 * - **States**: properties for a state such as `hover` or `focus-visible`.
 * - **Responsive**: properties from one of the theme's breakpoints up.
 *
 * Each section is a native `<details>` element (a heading that opens and
 * closes, also with the keyboard). Before, an element's style was edited as a
 * raw object, so adding a property meant first adding a `properties` object
 * by hand.
 *
 * The value is the stored style format: `{properties, states, responsive}`,
 * with empty parts left out (`null` for no style at all). Parts the editor
 * does not show (`extends`, effects, a state inside a state) are kept as they
 * are.
 *
 * Rows use the object editor's class names, so the token suggestions of
 * `attachTokenPicker` work here too.
 */

/** @typedef {{name: string, value: string}} Row */

/**
 * One state or breakpoint: its property rows, plus the parts of its style
 * the editor does not show.
 *
 * @typedef {{rows: Row[], rest: Record<string, any>}} Group
 */

/**
 * @typedef {object} StyleEditorOptions
 * @property {Record<string, any> | null} [value] The style.
 * @property {string[]} [states] The states that may be added, in order.
 * @property {{identifier: string, query: string}[]} [breakpoints]
 *   The theme's breakpoints, smallest first.
 * @property {(style: Record<string, any> | null, immediate: boolean) => void} [onChange]
 *   Called with the new style; `immediate` for added or removed entries.
 */

/** Property names offered while typing (any valid name may be typed). */
export const COMMON_PROPERTIES = [
  "align-items",
  "background-color",
  "border",
  "border-color",
  "border-radius",
  "border-width",
  "box-shadow",
  "color",
  "column-gap",
  "display",
  "flex-direction",
  "flex-wrap",
  "font-family",
  "font-size",
  "font-weight",
  "gap",
  "grid-template-columns",
  "height",
  "justify-content",
  "letter-spacing",
  "line-height",
  "margin",
  "margin-block",
  "margin-bottom",
  "margin-inline",
  "margin-left",
  "margin-right",
  "margin-top",
  "max-width",
  "min-height",
  "opacity",
  "padding",
  "padding-block",
  "padding-bottom",
  "padding-inline",
  "padding-left",
  "padding-right",
  "padding-top",
  "row-gap",
  "text-align",
  "text-decoration",
  "text-transform",
  "transform",
  "transition",
  "width",
];

/** What a CSS property name looks like (the server checks the same). */
const PROPERTY_NAME = /^-{0,2}[a-z][a-z0-9-]*$/;

/** Characters a value may not contain (the server checks the same). */
const FORBIDDEN_VALUE = /[;{}<>\\]/;

/**
 * Return the rows of a style's `properties`.
 *
 * @param {Record<string, any> | null | undefined} style
 * @returns {Row[]}
 */
function rowsOf(style) {
  const properties = style?.properties ?? {};
  return Object.entries(properties).map(([name, value]) => ({
    name,
    value: String(value),
  }));
}

/**
 * Return a style's parts other than `properties`.
 *
 * @param {Record<string, any> | null | undefined} style
 * @param {string[]} omit
 * @returns {Record<string, any>}
 */
function restOf(style, omit) {
  const rest = { ...(style ?? {}) };
  for (const key of omit) {
    delete rest[key];
  }
  return structuredClone(rest);
}

/**
 * Return the `properties` object of rows (rows without a name are skipped).
 *
 * @param {Row[]} rows
 * @returns {Record<string, string>}
 */
function propertiesOf(rows) {
  /** @type {Record<string, string>} */
  const properties = {};
  for (const row of rows) {
    const name = row.name.trim();
    if (name) {
      properties[name] = row.value.trim();
    }
  }
  return properties;
}

/**
 * Return a group as a style, or `null` if it is empty.
 *
 * @param {Group} group
 * @returns {Record<string, any> | null}
 */
function styleOf(group) {
  const style = { ...group.rest };
  const properties = propertiesOf(group.rows);
  if (Object.keys(properties).length) {
    style.properties = properties;
  }
  return Object.keys(style).length ? style : null;
}

export class StyleEditor {
  /**
   * @param {HTMLElement} container Filled with the editor (a `<fieldset>`
   *   works best).
   * @param {StyleEditorOptions} [options]
   */
  constructor(container, options = {}) {
    this.container = container;
    this.stateNames = options.states ?? ["hover", "focus-visible", "active"];
    this.breakpoints = options.breakpoints ?? [];
    this.onChange = options.onChange ?? (() => {});

    const style = options.value ?? {};
    /** @type {Row[]} */
    this.rows = rowsOf(style);
    /** @type {Map<string, Group>} */
    this.states = new Map(
      Object.entries(style.states ?? {}).map(([name, state]) => [
        name,
        { rows: rowsOf(state), rest: restOf(state, ["properties"]) },
      ]),
    );
    /** @type {Map<string, Group>} */
    this.responsive = new Map(
      Object.entries(style.responsive ?? {}).map(([name, part]) => [
        name,
        { rows: rowsOf(part), rest: restOf(part, ["properties"]) },
      ]),
    );
    /** Parts of the style the editor does not show (`extends`…). */
    this.rest = restOf(style, ["properties", "states", "responsive"]);

    /** Sections open now (kept when the editor redraws itself). */
    this.open = new Set(["properties"]);
    if (this.states.size) this.open.add("states");
    if (this.responsive.size) this.open.add("responsive");

    /** The last value sent, to send nothing when nothing changed. */
    this.lastSent = JSON.stringify(this.value);

    ensurePropertyList();
    this.render();
  }

  /**
   * The style, in its stored format, or `null` for none.
   *
   * @returns {Record<string, any> | null}
   */
  get value() {
    const style = { ...this.rest };
    const properties = propertiesOf(this.rows);
    if (Object.keys(properties).length) {
      style.properties = properties;
    }
    for (const [key, groups] of /** @type {const} */ ([
      ["states", this.states],
      ["responsive", this.responsive],
    ])) {
      /** @type {Record<string, any>} */
      const part = {};
      for (const [name, group] of groups) {
        const groupStyle = styleOf(group);
        if (groupStyle) {
          part[name] = groupStyle;
        }
      }
      if (Object.keys(part).length) {
        style[key] = part;
      }
    }
    return Object.keys(style).length ? style : null;
  }

  /**
   * Send the value if it changed.
   *
   * @param {boolean} immediate
   */
  emit(immediate) {
    const value = this.value;
    const serialized = JSON.stringify(value);
    if (serialized === this.lastSent) {
      return;
    }
    this.lastSent = serialized;
    this.onChange(value, immediate);
  }

  /* ------------------------------------------------------------------ */
  /* Drawing                                                             */
  /* ------------------------------------------------------------------ */

  render() {
    const legend = document.createElement("legend");
    legend.textContent = "Style";

    this.container.classList.add("mcms-style-editor");
    this.container.replaceChildren(
      legend,
      this.section("properties", "Properties", this.rows.length, (body) => {
        this.renderRows(body, this.rows, "property");
      }),
      this.section("states", "States", this.states.size, (body) => {
        this.renderGroups(body, this.states, "state");
      }),
      this.section("responsive", "Responsive", this.responsive.size, (body) => {
        this.renderGroups(body, this.responsive, "breakpoint");
      }),
    );
  }

  /**
   * A collapsible section.
   *
   * @param {string} key
   * @param {string} title
   * @param {number} count Shown after the title when not zero.
   * @param {(body: HTMLElement) => void} fill
   * @returns {HTMLDetailsElement}
   */
  section(key, title, count, fill) {
    const details = document.createElement("details");
    details.className = "mcms-style-section";
    details.dataset.section = key;
    details.open = this.open.has(key);
    details.addEventListener("toggle", () => {
      if (details.open) this.open.add(key);
      else this.open.delete(key);
    });

    const summary = document.createElement("summary");
    summary.textContent = title;
    if (count) {
      const badge = document.createElement("span");
      badge.className = "mcms-style-count";
      badge.textContent = String(count);
      summary.append(" ", badge);
    }

    const body = document.createElement("div");
    body.className = "mcms-style-body";
    fill(body);

    details.append(summary, body);
    return details;
  }

  /**
   * Property rows and an "Add property" button.
   *
   * @param {HTMLElement} body
   * @param {Row[]} rows
   * @param {string} label For the button's accessible name.
   */
  renderRows(body, rows, label) {
    const list = document.createElement("div");
    list.className = "mcms-style-rows";
    rows.forEach((row) => list.appendChild(this.renderRow(rows, row)));

    const add = this.button("+ Add property", `Add a ${label} property`, () => {
      const row = { name: "", value: "" };
      rows.push(row);
      const element = this.renderRow(rows, row);
      list.appendChild(element);
      /** @type {HTMLInputElement} */ (element.querySelector("input"))?.focus();
    });
    add.classList.add("mcms-style-add");

    body.append(list, add);
  }

  /**
   * One property: its name, its value, and a remove button.
   *
   * @param {Row[]} rows
   * @param {Row} row
   * @returns {HTMLElement}
   */
  renderRow(rows, row) {
    const element = document.createElement("div");
    element.className = "mcms-object-editor-row mcms-style-row";

    const name = document.createElement("input");
    name.type = "text";
    name.className = "mcms-object-editor-key";
    name.placeholder = "property";
    name.value = row.name;
    name.setAttribute("list", "mcms-css-properties");
    name.setAttribute("aria-label", "CSS property");
    name.autocomplete = "off";
    name.spellcheck = false;

    const value = document.createElement("input");
    value.type = "text";
    value.className = "mcms-object-editor-input";
    value.placeholder = "value";
    value.value = row.value;
    value.setAttribute("aria-label", "Value");
    value.autocomplete = "off";
    value.spellcheck = false;

    const check = () => {
      const nameOk = !row.name.trim() || PROPERTY_NAME.test(row.name.trim());
      const valueOk = !FORBIDDEN_VALUE.test(row.value);
      name.classList.toggle("is-invalid", !nameOk);
      value.classList.toggle("is-invalid", !valueOk);
      name.title = nameOk
        ? ""
        : "Lowercase letters, digits and '-' (margin-top).";
      value.title = valueOk ? "" : "Values may not contain ; { } < > or \\.";
      return nameOk && valueOk;
    };

    name.addEventListener("input", () => {
      row.name = name.value;
      if (check()) this.emit(false);
    });
    value.addEventListener("input", () => {
      row.value = value.value;
      if (check()) this.emit(false);
    });

    const remove = this.button("×", "Remove this property", () => {
      rows.splice(rows.indexOf(row), 1);
      element.remove();
      this.emit(true);
    });
    remove.classList.add("mcms-object-editor-remove");

    check();
    element.append(name, value, remove);
    return element;
  }

  /**
   * The states or breakpoints in use, and a way to add another.
   *
   * @param {HTMLElement} body
   * @param {Map<string, Group>} groups
   * @param {"state" | "breakpoint"} kind
   */
  renderGroups(body, groups, kind) {
    for (const [name, group] of groups) {
      const details = document.createElement("details");
      details.className = "mcms-style-group";
      details.open = true;

      const summary = document.createElement("summary");
      const title = document.createElement("span");
      title.textContent = kind === "state" ? `:${name}` : name;
      summary.appendChild(title);
      if (kind === "breakpoint") {
        const query = this.breakpoints.find((b) => b.identifier === name);
        const hint = document.createElement("span");
        hint.className = "mcms-style-hint";
        hint.textContent = query ? query.query : "(not in this theme)";
        summary.append(" ", hint);
      }
      const remove = this.button("×", `Remove ${name}`, (event) => {
        event.preventDefault();
        groups.delete(name);
        this.emit(true);
        this.render();
      });
      remove.classList.add("mcms-object-editor-remove");
      summary.appendChild(remove);

      const groupBody = document.createElement("div");
      groupBody.className = "mcms-style-body";
      this.renderRows(groupBody, group.rows, name);

      details.append(summary, groupBody);
      body.appendChild(details);
    }

    const options =
      kind === "state"
        ? this.stateNames.map((name) => ({ value: name, label: `:${name}` }))
        : this.breakpoints.map((b) => ({
            value: b.identifier,
            label: `${b.identifier} ${b.query}`,
          }));
    const free = options.filter((option) => !groups.has(option.value));

    if (free.length === 0) {
      if (kind === "breakpoint" && this.breakpoints.length === 0) {
        const note = document.createElement("p");
        note.className = "mcms-style-hint";
        note.textContent = "The theme has no breakpoints.";
        body.appendChild(note);
      }
      return;
    }

    const adder = document.createElement("div");
    adder.className = "mcms-style-adder";
    const select = document.createElement("select");
    select.setAttribute(
      "aria-label",
      kind === "state" ? "State" : "Breakpoint",
    );
    for (const option of free) {
      const element = document.createElement("option");
      element.value = option.value;
      element.textContent = option.label;
      select.appendChild(element);
    }
    const add = this.button(
      kind === "state" ? "+ Add state" : "+ Add breakpoint",
      "",
      () => {
        groups.set(select.value, { rows: [{ name: "", value: "" }], rest: {} });
        // Nothing to send yet: an empty state or breakpoint is no style.
        this.render();
        /** @type {HTMLInputElement | null} */ (
          this.container.querySelector(
            `details[data-section="${kind === "state" ? "states" : "responsive"}"] .mcms-style-group:last-of-type input`,
          )
        )?.focus();
      },
    );
    adder.append(select, add);
    body.appendChild(adder);
  }

  /**
   * A button that does not submit forms.
   *
   * @param {string} text
   * @param {string} label Accessible name, if different from the text.
   * @param {(event: MouseEvent) => void} onClick
   * @returns {HTMLButtonElement}
   */
  button(text, label, onClick) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = text;
    if (label) {
      button.setAttribute("aria-label", label);
      button.title = label;
    }
    button.addEventListener("click", onClick);
    return button;
  }
}

/** Add the `<datalist>` of common property names to the page, once. */
function ensurePropertyList() {
  if (document.getElementById("mcms-css-properties")) {
    return;
  }
  const list = document.createElement("datalist");
  list.id = "mcms-css-properties";
  for (const name of COMMON_PROPERTIES) {
    const option = document.createElement("option");
    option.value = name;
    list.appendChild(option);
  }
  document.body.appendChild(list);
}
