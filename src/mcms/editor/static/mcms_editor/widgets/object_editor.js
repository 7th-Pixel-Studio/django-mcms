// @ts-check
/**
 * MCMS Object Editor.
 *
 * A reusable, recursive editor for JavaScript objects.
 *
 * Supported datatypes:
 * - string  -> <input type="text">
 * - number  -> <input type="number">
 * - boolean -> <input type="checkbox">
 * - object  -> nested ObjectEditor
 * - list    -> <textarea> holding a JSON array (query filters and order)
 *
 * The onChange callback receives the complete updated object after
 * every committed change.
 *
 * @typedef {Object} ObjectEditorOptions
 * @property {Record<string, unknown>} [value]
 * @property {(value: Record<string, unknown>, isEmpty?: boolean) => void} [onChange]
 * @property {(error: Error) => void} [onError]
 */
export class ObjectEditor {
  /**
   * Create an object editor.
   *
   * @param {HTMLElement} container - Element that will contain the editor.
   * @param {ObjectEditorOptions} options - Editor configuration.
   */
  constructor(container, label, options = {}) {
    if (!(container instanceof HTMLElement)) {
      throw new TypeError("ObjectEditor requires a valid HTML container.");
    }

    this.container = container;
    this.label = label;

    this.options = {
      value: {},
      onChange: () => {},
      onError: (error) => console.error(error),
      ...options,
    };

    // The editor operates on its own object to avoid mutating the
    // object originally supplied by the caller.
    this.value = this.normalizeObject(this.options.value);
    this.emptyState = Object.keys(this.value).length === 0;

    // Keep nested editor instances available for cleanup and debugging.
    this.children = new Set();

    this.render();
  }

  /**
   * Determine whether a value is a plain object.
   *
   * Arrays and null are deliberately excluded because this editor
   * models key/value objects, not arrays or arbitrary class instances.
   *
   * @param {unknown} value
   * @returns {boolean}
   */
  static isPlainObject(value) {
    if (value === null || typeof value !== "object") {
      return false;
    }

    const prototype = Object.getPrototypeOf(value);

    return prototype === Object.prototype || prototype === null;
  }

  /**
   * Detect a value's supported datatype.
   *
   * @param {unknown} value
   * @returns {"string" | "number" | "boolean" | "object" | "list"}
   */
  static detectType(value) {
    if (typeof value === "boolean") {
      return "boolean";
    }

    if (typeof value === "number") {
      return "number";
    }

    if (ObjectEditor.isPlainObject(value)) {
      return "object";
    }

    // Before C48 arrays fell through to "string", so editing any other
    // property saved a query's filter or order as text.
    if (Array.isArray(value)) {
      return "list";
    }

    // Strings, null and unsupported values default to string.
    return "string";
  }

  /**
   * Convert a value to the requested datatype.
   *
   * Empty numeric inputs become null until a number is entered.
   * Empty or invalid numeric values therefore never become NaN.
   *
   * @param {unknown} value
   * @param {"string" | "number" | "boolean" | "object" | "list"} type
   * @returns {unknown}
   */
  static convertValue(value, type) {
    switch (type) {
      case "string":
        return value == null ? "" : String(value);

      case "number": {
        if (value === "" || value === null || value === undefined) {
          return null;
        }

        const number = Number(value);

        return Number.isFinite(number) ? number : null;
      }

      case "boolean":
        if (typeof value === "string") {
          return ["true", "1", "yes"].includes(value.trim().toLowerCase());
        }

        return Boolean(value);

      case "object":
        return ObjectEditor.isPlainObject(value) ? structuredClone(value) : {};

      case "list": {
        if (Array.isArray(value)) {
          return structuredClone(value);
        }
        const parsed = ObjectEditor.parseList(value);
        return parsed ?? [];
      }

      default:
        throw new TypeError(`Unsupported ObjectEditor datatype: ${type}`);
    }
  }

  /**
   * Parse JSON text as a list.
   *
   * @param {unknown} text
   * @returns {unknown[] | null} The list, or null when the text is not a
   *   JSON array.
   */
  static parseList(text) {
    if (typeof text !== "string" || text.trim() === "") {
      return null;
    }
    try {
      const value = JSON.parse(text);
      return Array.isArray(value) ? value : null;
    } catch {
      return null;
    }
  }

  /**
   * Return a plain-object copy of the supplied initial value.
   *
   * @param {unknown} value
   * @returns {Record<string, unknown>}
   */
  normalizeObject(value) {
    if (!ObjectEditor.isPlainObject(value)) {
      return {};
    }

    return /** @type {Record<string, unknown>} */ (structuredClone(value));
  }

  /**
   * Create an HTML element with an optional CSS class.
   *
   * @param {string} tag
   * @param {string} className
   * @returns {HTMLElement}
   */
  createElement(tag, className = "") {
    const element = document.createElement(tag);

    if (className) {
      element.className = className;
    }

    return element;
  }

  /**
   * Render the complete editor.
   *
   * Use this for initial rendering or when replacing the entire value.
   * Individual edits update their row instead of rerendering the editor,
   * preventing focus from being lost while typing.
   */
  render() {
    this.destroyChildren();
    this.container.replaceChildren();

    this.container.classList.add("property-field-set");
    this.container.classList.add("mcms-object-editor");

    const styleLabel = document.createElement("legend");
    styleLabel.textContent = this.label ?? "Object Editor";
    this.container.appendChild(styleLabel);

    this.rowsContainer = this.createElement("div", "mcms-object-editor-rows");

    this.container.appendChild(this.rowsContainer);

    for (const [key, value] of Object.entries(this.value)) {
      this.renderRow(key, value);
    }

    const addButton = this.createElement("button", "mcms-object-editor-add");

    /** @type {HTMLInputElement} */ (addButton).type = "button";
    addButton.textContent = "+ Add property";

    addButton.addEventListener("click", () => {
      this.addProperty();
    });

    this.container.appendChild(addButton);
  }

  /**
   * Create one editable property row.
   *
   * @param {string} initialKey
   * @param {unknown} initialValue
   */
  renderRow(initialKey, initialValue) {
    let currentKey = initialKey;
    let currentValue = initialValue;

    const row = this.createElement("div", "mcms-object-editor-row");

    const keyInput = this.createElement("input", "mcms-object-editor-key");

    /** @type {HTMLInputElement} */ (keyInput).type = "text";
    /** @type {HTMLInputElement} */ (keyInput).value = currentKey;
    /** @type {HTMLInputElement} */ (keyInput).placeholder = "Property key";
    keyInput.setAttribute("aria-label", "Property key");
    /** @type {HTMLInputElement} */ (keyInput).autocomplete = "off";

    const typeSelect = this.createElement("select", "mcms-object-editor-type");

    typeSelect.setAttribute("aria-label", "Property datatype");

    for (const type of ["string", "number", "boolean", "object", "list"]) {
      const option = this.createElement("option");
      /** @type {HTMLInputElement} */ (option).value = type;
      option.textContent = type.charAt(0).toUpperCase() + type.slice(1);

      typeSelect.appendChild(option);
    }

    /** @type {HTMLInputElement} */ (typeSelect).value =
      ObjectEditor.detectType(currentValue);

    const valueContainer = this.createElement(
      "div",
      "mcms-object-editor-value",
    );
    valueContainer.classList.add("full-width");

    const removeButton = this.createElement(
      "button",
      "mcms-object-editor-remove",
    );

    /** @type {HTMLInputElement} */ (removeButton).type = "button";
    removeButton.textContent = "×";
    removeButton.title = "Remove property";
    removeButton.setAttribute("aria-label", "Remove property");

    row.append(keyInput, typeSelect, valueContainer, removeButton);
    this.rowsContainer.appendChild(row);

    /**
     * Commit a key rename while preserving the property's value.
     *
     * Duplicate keys are rejected instead of silently overwriting
     * another property's value.
     */
    const renameProperty = () => {
      const nextKey = /** @type {HTMLInputElement} */ (keyInput).value.trim();

      if (!nextKey) {
        /** @type {HTMLInputElement} */ (keyInput).setCustomValidity(
          "A property key is required.",
        );
        return;
      }

      if (nextKey !== currentKey && Object.hasOwn(this.value, nextKey)) {
        /** @type {HTMLInputElement} */ (keyInput).setCustomValidity(
          "A property with this key already exists.",
        );
        return;
      }

      /** @type {HTMLInputElement} */ (keyInput).setCustomValidity("");

      if (nextKey === currentKey) {
        return;
      }

      const nextObject = {};

      for (const [key, value] of Object.entries(this.value)) {
        nextObject[key === currentKey ? nextKey : key] = value;
      }

      this.value = /** @type {Record<string, unknown>} */ (nextObject);
      currentKey = nextKey;

      this.emitChange();
    };

    keyInput.addEventListener("change", renameProperty);

    keyInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        keyInput.blur();
      }
    });

    /**
     * Rebuild only the value control when the datatype changes.
     */
    const renderValueControl = (type) => {
      const previousValue = currentValue;

      currentValue = ObjectEditor.convertValue(previousValue, type);

      this.value[currentKey] = currentValue;

      this.destroyChildrenFor(valueContainer);
      valueContainer.replaceChildren();

      if (type === "string") {
        const input = this.createElement("input", "mcms-object-editor-input");

        /** @type {HTMLInputElement} */ (input).type = "text";
        /** @type {HTMLInputElement} */ (input).value = String(
          currentValue ?? "",
        );
        input.setAttribute("aria-label", `${currentKey} value`);

        input.addEventListener("input", () => {
          currentValue = /** @type {HTMLInputElement} */ (input).value;
          this.value[currentKey] = currentValue;
          this.emitChange();
        });

        valueContainer.appendChild(input);
      }

      if (type === "number") {
        const input = this.createElement("input", "mcms-object-editor-input");

        /** @type {HTMLInputElement} */ (input).type = "number";
        /** @type {HTMLInputElement} */ (input).step = "any";
        /** @type {HTMLInputElement} */ (input).value = String(
          currentValue ?? "",
        );
        input.setAttribute("aria-label", `${currentKey} value`);

        input.addEventListener("input", () => {
          currentValue = ObjectEditor.convertValue(
            /** @type {HTMLInputElement} */ (input).value,
            "number",
          );

          this.value[currentKey] = currentValue;
          this.emitChange();
        });

        valueContainer.appendChild(input);
      }

      if (type === "boolean") {
        const label = this.createElement(
          "label",
          "mcms-object-editor-checkbox",
        );

        const input = this.createElement("input");

        /** @type {HTMLInputElement} */ (input).type = "checkbox";
        /** @type {HTMLInputElement} */ (input).checked = currentValue === true;
        input.setAttribute("aria-label", `${currentKey} value`);

        input.addEventListener("change", () => {
          currentValue = /** @type {HTMLInputElement} */ (input).checked;
          this.value[currentKey] = currentValue;
          this.emitChange();
        });

        label.appendChild(input);
        label.appendChild(document.createTextNode(" Enabled"));

        valueContainer.appendChild(label);
      }

      if (type === "list") {
        const input = this.createElement(
          "textarea",
          "mcms-object-editor-input",
        );

        /** @type {HTMLTextAreaElement} */ (input).rows = 3;
        /** @type {HTMLTextAreaElement} */ (input).value = JSON.stringify(
          currentValue ?? [],
        );
        input.setAttribute("aria-label", `${currentKey} value (JSON list)`);

        input.addEventListener("input", () => {
          const parsed = ObjectEditor.parseList(
            /** @type {HTMLTextAreaElement} */ (input).value,
          );

          // Only a valid JSON list is sent; until then the field is marked.
          input.classList.toggle("is-invalid", parsed === null);
          if (parsed === null) {
            return;
          }
          currentValue = parsed;
          this.value[currentKey] = currentValue;
          this.emitChange();
        });

        valueContainer.appendChild(input);
      }

      if (type === "object") {
        const nestedContainer = this.createElement(
          "div",
          "mcms-object-editor-nested",
        );

        valueContainer.appendChild(nestedContainer);

        const childEditor = new ObjectEditor(nestedContainer, currentKey, {
          value: /** @type {Record<string, unknown>} */ (currentValue),
          onChange: (updatedObject) => {
            // currentValue = updatedObject;
            this.value[currentKey] = updatedObject;
            this.emitChange();
          },
          onError: this.options.onError,
        });

        this.children.add(childEditor);
      }
    };

    typeSelect.addEventListener("change", () => {
      renderValueControl(/** @type {HTMLInputElement} */ (typeSelect).value);
      this.emitChange();
    });

    removeButton.addEventListener("click", () => {
      this.destroyChildrenFor(valueContainer);
      delete this.value[currentKey];
      row.remove();
      this.emitChange();
    });

    renderValueControl(/** @type {HTMLInputElement} */ (typeSelect).value);
  }

  /**
   * Add a new property with a unique key.
   */
  addProperty() {
    let index = Object.keys(this.value).length + 1;
    let key = `property_${index}`;

    while (Object.hasOwn(this.value, key)) {
      index += 1;
      key = `property_${index}`;
    }

    this.value[key] = "";

    this.renderRow(key, "");
    this.emitChange();
  }

  /**
   * Notify the consumer with a detached copy of the current object.
   *
   * structuredClone prevents consumers from accidentally mutating
   * this editor's internal state through the callback argument.
   */
  emitChange() {
    try {
      this.options.onChange(structuredClone(this.value), this.emptyState);
      this.emptyState = Object.keys(this.value).length === 0;
    } catch (error) {
      this.options.onError(error);
    }
  }

  /**
   * Destroy nested editors contained by a particular element.
   *
   * @param {HTMLElement} container
   */
  destroyChildrenFor(container) {
    for (const child of this.children) {
      if (container.contains(child.container)) {
        child.destroy();
        this.children.delete(child);
      }
    }
  }

  /**
   * Destroy all nested editor instances.
   */
  destroyChildren() {
    for (const child of this.children) {
      child.destroy();
    }

    this.children.clear();
  }

  /**
   * Replace the current object and render it again.
   *
   * @param {Record<string, unknown>} value
   * @param {boolean} notify Whether to call onChange after replacement.
   */
  setValue(value, notify = false) {
    this.value = this.normalizeObject(value);
    this.render();

    if (notify) {
      this.emitChange();
    }
  }

  /**
   * Get a detached copy of the current object.
   *
   * @returns {Record<string, unknown>}
   */
  getValue() {
    return structuredClone(this.value);
  }

  /**
   * Release nested editors and clear the container.
   */
  destroy() {
    this.destroyChildren();
    this.container.replaceChildren();
    this.container.classList.remove("mcms-object-editor");
  }
}

// Plugins written before M5 use the global (absent when tested in Node).
if (typeof window !== "undefined") {
  window.ObjectEditor = ObjectEditor;
}
