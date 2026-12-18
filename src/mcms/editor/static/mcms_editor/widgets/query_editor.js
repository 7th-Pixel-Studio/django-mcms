// @ts-check
/**
 * The query editor of a data context.
 *
 * The parts MCMS knows (``mcms.data.query``) are added with a button each and
 * edited with the right input, so nobody has to type a property name or pick
 * a type:
 *
 * | Button       | Stored as                                  | Input |
 * | ------------ | ------------------------------------------ | ----- |
 * | + Lookup     | ``lookup: {field, value}``                 | field list, value (Insert data) |
 * | + Required   | ``required: true``                         | checkbox |
 * | + Filter     | ``filter: [{field, op, value}, …]``        | rows: field, operator, value |
 * | + Order      | ``order: ["-published_at", "title"]``      | rows: field, direction |
 * | + Limit      | ``limit: 10``                              | number |
 * | + Pagination | ``pagination: {key, per_page}``            | key, number per page |
 *
 * Anything else in the query stays editable under **Other properties** (the
 * object editor), after the known parts. MCMS's own queries ignore such keys;
 * they are for a project's own resolvers.
 *
 * @module
 */

import { ObjectEditor } from "./object_editor.js";

/** The filter operators of ``mcms.data.query.OPERATORS``, with labels. */
export const OPERATORS = /** @type {const} */ ([
  ["eq", "is"],
  ["ne", "is not"],
  ["contains", "contains"],
  ["icontains", "contains (any case)"],
  ["gt", "greater than"],
  ["gte", "at least"],
  ["lt", "less than"],
  ["lte", "at most"],
  ["in", "is one of (a, b, c)"],
  ["isnull", "is empty"],
]);

/** The query parts this editor knows, in the order they are shown. */
export const KNOWN_PARTS = /** @type {const} */ ([
  ["lookup", "Lookup", "Find one record by a field (a page per record)."],
  ["required", "Required", "Answer 404 when nothing is found."],
  ["filter", "Filter", "Only records that match every condition."],
  ["order", "Order", "Sort the records."],
  ["limit", "Limit", "At most this many records."],
  ["pagination", "Pagination", "Pages of records (?<key>_page=2)."],
]);

/** @type {Set<string>} */
const KNOWN = new Set(KNOWN_PARTS.map(([key]) => key));

/**
 * @typedef {object} QueryEditorOptions
 * @property {Record<string, any> | null | undefined} value The query.
 * @property {string[] | null} [fields] The source's fields (for the lists);
 *   ``null`` when unknown: fields are typed.
 * @property {string[] | null} [lookupFields] Fields a lookup may use.
 * @property {string} [defaultKey] Pagination key offered (the context name).
 * @property {(field: HTMLElement, input: HTMLInputElement) => void} [attachDataPicker]
 *   Adds an Insert data menu to a value input.
 * @property {(query: Record<string, any>, immediate: boolean) => void} [onChange]
 */

/**
 * Split a query into the parts this editor shows and the rest.
 *
 * @param {Record<string, any> | null | undefined} query
 */
export function splitQuery(query) {
  const value = query ?? {};
  const rest = /** @type {Record<string, any>} */ ({});
  for (const [key, part] of Object.entries(value)) {
    if (!KNOWN.has(key)) {
      rest[key] = structuredClone(part);
    }
  }
  const lookup =
    value.lookup && typeof value.lookup === "object" ? value.lookup : null;
  return {
    lookup: lookup
      ? {
          field: String(lookup.field ?? "pk"),
          value: String(lookup.value ?? ""),
        }
      : null,
    required: "required" in value ? Boolean(value.required) : null,
    filter: Array.isArray(value.filter)
      ? value.filter.map((/** @type {any} */ condition) => ({
          field: String(condition?.field ?? ""),
          op: String(condition?.op ?? "eq"),
          value: Array.isArray(condition?.value)
            ? condition.value.join(", ")
            : String(condition?.value ?? ""),
        }))
      : null,
    order: Array.isArray(value.order)
      ? value.order.map((/** @type {any} */ name) => {
          const text = String(name);
          return { field: text.replace(/^-/, ""), desc: text.startsWith("-") };
        })
      : null,
    limit: "limit" in value ? value.limit : null,
    pagination:
      value.pagination && typeof value.pagination === "object"
        ? {
            key: String(value.pagination.key ?? ""),
            per_page: Number(value.pagination.per_page ?? 10),
          }
        : null,
    rest,
  };
}

/**
 * Join the parts back into a query (empty rows are left out).
 *
 * @param {ReturnType<typeof splitQuery>} parts
 * @returns {Record<string, any>}
 */
export function joinQuery(parts) {
  /** @type {Record<string, any>} */
  const query = {};
  if (parts.lookup) {
    query.lookup = {
      field: parts.lookup.field || "pk",
      value: parts.lookup.value,
    };
  }
  if (parts.required !== null) {
    query.required = parts.required;
  }
  if (parts.filter) {
    query.filter = parts.filter
      .filter((condition) => condition.field.trim())
      .map((condition) => {
        /** @type {any} */
        let value = condition.value;
        if (condition.op === "in") {
          value = condition.value
            .split(",")
            .map((item) => item.trim())
            .filter(Boolean);
        } else if (condition.op === "isnull") {
          value = condition.value !== "false";
        }
        return { field: condition.field.trim(), op: condition.op, value };
      });
  }
  if (parts.order) {
    query.order = parts.order
      .filter((item) => item.field.trim())
      .map((item) => `${item.desc ? "-" : ""}${item.field.trim()}`);
  }
  if (
    parts.limit !== null &&
    parts.limit !== "" &&
    !Number.isNaN(Number(parts.limit))
  ) {
    query.limit = Number(parts.limit);
  }
  if (parts.pagination) {
    query.pagination = {
      key: parts.pagination.key,
      per_page: parts.pagination.per_page || 10,
    };
  }
  return { ...query, ...parts.rest };
}

export class QueryEditor {
  /**
   * @param {HTMLElement} container Filled with the editor (a ``<fieldset>``).
   * @param {QueryEditorOptions} options
   */
  constructor(container, options) {
    this.container = container;
    this.fields = options.fields ?? null;
    this.lookupFields = options.lookupFields ?? this.fields;
    this.defaultKey = options.defaultKey ?? "";
    this.attachDataPicker = options.attachDataPicker ?? (() => {});
    this.onChange = options.onChange ?? (() => {});
    this.parts = splitQuery(options.value);
    this.lastSent = JSON.stringify(joinQuery(this.parts));
    this.render();
  }

  /** The query. */
  get value() {
    return joinQuery(this.parts);
  }

  /**
   * Send the query if it changed.
   *
   * @param {boolean} immediate
   */
  emit(immediate) {
    const value = this.value;
    const serialized = JSON.stringify(value);
    if (serialized !== this.lastSent) {
      this.lastSent = serialized;
      this.onChange(value, immediate);
    }
  }

  /* ---------------------------------------------------------------- */

  render() {
    const legend = document.createElement("legend");
    legend.textContent = "Query";
    this.container.classList.add("mcms-query-editor");
    this.container.replaceChildren(legend);

    for (const [key, label, help] of KNOWN_PARTS) {
      if (this.parts[key] !== null) {
        this.container.appendChild(this.part(key, label, help));
      }
    }

    // Buttons for the parts not used yet.
    const adders = document.createElement("div");
    adders.className = "mcms-query-adders";
    for (const [key, label, help] of KNOWN_PARTS) {
      if (this.parts[key] === null) {
        adders.appendChild(
          this.button(`+ ${label}`, help, () => {
            this.add(key);
            this.emit(true);
            this.render();
            /** @type {HTMLElement | null} */ (
              this.container.querySelector(
                `[data-part="${key}"] input, [data-part="${key}"] select`,
              )
            )?.focus();
          }),
        );
      }
    }
    if (adders.childElementCount) {
      this.container.appendChild(adders);
    }

    // Anything else, as raw properties.
    const other = document.createElement("details");
    other.className = "mcms-query-other";
    other.open = Object.keys(this.parts.rest).length > 0;
    const summary = document.createElement("summary");
    summary.textContent = "Other properties";
    const body = document.createElement("div");
    const hint = document.createElement("p");
    hint.className = "mcms-query-other-hint";
    hint.textContent =
      "For your own data resolvers: MCMS's sources ignore these keys " +
      "(the event console says so).";
    new ObjectEditor(body, "", {
      value: this.parts.rest,
      onChange: (
        /** @type {Record<string, any>} */ value,
        immediate = false,
      ) => {
        const rest = { ...value };
        for (const key of KNOWN) {
          delete rest[key];
        }
        this.parts.rest = structuredClone(rest);
        this.emit(immediate);
      },
    });
    other.append(summary, hint, body);
    this.container.appendChild(other);
  }

  /**
   * Start a part with sensible values.
   *
   * @param {string} key
   */
  add(key) {
    const first = this.fields?.[0] ?? "";
    switch (key) {
      case "lookup":
        this.parts.lookup = {
          field: this.lookupFields?.[1] ?? "pk",
          value: "",
        };
        break;
      case "required":
        this.parts.required = true;
        break;
      case "filter":
        this.parts.filter = [{ field: first, op: "eq", value: "" }];
        break;
      case "order":
        this.parts.order = [{ field: first, desc: false }];
        break;
      case "limit":
        this.parts.limit = 10;
        break;
      case "pagination":
        this.parts.pagination = {
          key: this.defaultKey || "items",
          per_page: 10,
        };
        break;
    }
  }

  /**
   * One part, with its inputs and a remove button.
   *
   * @param {string} key
   * @param {string} label
   * @param {string} help
   * @returns {HTMLElement}
   */
  part(key, label, help) {
    const element = document.createElement("div");
    element.className = "mcms-query-part";
    element.dataset.part = key;

    const header = document.createElement("div");
    header.className = "mcms-query-part-header";
    const title = document.createElement("strong");
    title.textContent = label;
    title.title = help;
    const remove = this.button("×", `Remove ${label.toLowerCase()}`, () => {
      // @ts-ignore - every known part can be null
      this.parts[key] = null;
      this.emit(true);
      this.render();
    });
    remove.classList.add("mcms-object-editor-remove");
    header.append(title, remove);
    element.appendChild(header);

    const body = document.createElement("div");
    body.className = "mcms-query-part-body";
    element.appendChild(body);

    if (key === "lookup" && this.parts.lookup) {
      const lookup = this.parts.lookup;
      body.append(
        this.fieldChoice(lookup.field, this.lookupFields, (value) => {
          lookup.field = value;
          this.emit(true);
        }),
        this.valueInput(lookup.value, "value, e.g. --url.slug--", (value) => {
          lookup.value = value;
          this.emit(false);
        }),
      );
    } else if (key === "required") {
      const label = document.createElement("label");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = Boolean(this.parts.required);
      box.addEventListener("change", () => {
        this.parts.required = box.checked;
        this.emit(true);
      });
      label.append(box, " Answer 404 when nothing is found");
      body.appendChild(label);
    } else if (key === "filter" && this.parts.filter) {
      this.rows(
        body,
        this.parts.filter,
        "+ Add condition",
        () => ({
          field: this.fields?.[0] ?? "",
          op: "eq",
          value: "",
        }),
        (row, condition) => {
          const op = document.createElement("select");
          op.setAttribute("aria-label", "Operator");
          for (const [value, text] of OPERATORS) {
            const option = new Option(
              text,
              value,
              false,
              value === condition.op,
            );
            op.appendChild(option);
          }
          op.addEventListener("change", () => {
            condition.op = op.value;
            this.emit(true);
          });
          row.append(
            this.fieldChoice(condition.field, this.fields, (value) => {
              condition.field = value;
              this.emit(true);
            }),
            op,
            this.valueInput(condition.value, "value", (value) => {
              condition.value = value;
              this.emit(false);
            }),
          );
        },
      );
    } else if (key === "order" && this.parts.order) {
      this.rows(
        body,
        this.parts.order,
        "+ Add field",
        () => ({
          field: this.fields?.[0] ?? "",
          desc: false,
        }),
        (row, item) => {
          const direction = document.createElement("select");
          direction.setAttribute("aria-label", "Direction");
          direction.append(
            new Option("ascending (A–Z, 1–9)", "asc", false, !item.desc),
            new Option("descending (Z–A, 9–1)", "desc", false, item.desc),
          );
          direction.addEventListener("change", () => {
            item.desc = direction.value === "desc";
            this.emit(true);
          });
          row.append(
            this.fieldChoice(item.field, this.fields, (value) => {
              item.field = value;
              this.emit(true);
            }),
            direction,
          );
        },
      );
    } else if (key === "limit") {
      const input = document.createElement("input");
      input.type = "number";
      input.min = "1";
      input.value = String(this.parts.limit ?? "");
      input.setAttribute("aria-label", "Limit");
      input.addEventListener("input", () => {
        this.parts.limit = input.value === "" ? "" : Number(input.value);
        this.emit(false);
      });
      body.appendChild(input);
    } else if (key === "pagination" && this.parts.pagination) {
      const pagination = this.parts.pagination;
      const keyInput = this.labelled("Key", "text", pagination.key, (value) => {
        pagination.key = value;
        this.emit(false);
      });
      const perPage = this.labelled(
        "Per page",
        "number",
        String(pagination.per_page),
        (value) => {
          pagination.per_page = Number(value) || 10;
          this.emit(false);
        },
      );
      body.append(keyInput, perPage);
    }
    return element;
  }

  /**
   * A list of rows with a remove button each and an add button.
   *
   * @template T
   * @param {HTMLElement} body
   * @param {T[]} items
   * @param {string} addLabel
   * @param {() => T} create
   * @param {(row: HTMLElement, item: T) => void} fill
   */
  rows(body, items, addLabel, create, fill) {
    const list = document.createElement("div");
    list.className = "mcms-query-rows";
    const draw = (/** @type {T} */ item) => {
      const row = document.createElement("div");
      row.className = "mcms-query-row";
      fill(row, item);
      const remove = this.button("×", "Remove", () => {
        items.splice(items.indexOf(item), 1);
        row.remove();
        this.emit(true);
      });
      remove.classList.add("mcms-object-editor-remove");
      row.appendChild(remove);
      list.appendChild(row);
      return row;
    };
    items.forEach(draw);
    const add = this.button(addLabel, "", () => {
      const item = create();
      items.push(item);
      /** @type {HTMLElement | null} */ (
        draw(item).querySelector("select, input")
      )?.focus();
      this.emit(true);
    });
    add.classList.add("mcms-query-add-row");
    body.append(list, add);
  }

  /**
   * A field: a list of the source's fields, or a text input if unknown.
   *
   * @param {string} value
   * @param {string[] | null} fields
   * @param {(value: string) => void} onChange
   * @returns {HTMLElement}
   */
  fieldChoice(value, fields, onChange) {
    if (!fields || fields.length === 0) {
      const input = document.createElement("input");
      input.type = "text";
      input.placeholder = "field";
      input.value = value;
      input.setAttribute("aria-label", "Field");
      input.addEventListener("input", () => onChange(input.value.trim()));
      return input;
    }
    const select = document.createElement("select");
    select.setAttribute("aria-label", "Field");
    const names =
      fields.includes(value) || !value ? fields : [...fields, value];
    for (const name of names) {
      select.appendChild(new Option(name, name, false, name === value));
    }
    select.addEventListener("change", () => onChange(select.value));
    return select;
  }

  /**
   * A value input with an Insert data menu.
   *
   * @param {string} value
   * @param {string} placeholder
   * @param {(value: string) => void} onChange
   * @returns {HTMLElement}
   */
  valueInput(value, placeholder, onChange) {
    const wrapper = document.createElement("div");
    wrapper.className = "mcms-query-value";
    const input = document.createElement("input");
    input.type = "text";
    input.placeholder = placeholder;
    input.value = value;
    input.setAttribute("aria-label", "Value");
    input.addEventListener("input", () => onChange(input.value));
    wrapper.appendChild(input);
    this.attachDataPicker(wrapper, input);
    return wrapper;
  }

  /**
   * A labelled input.
   *
   * @param {string} text
   * @param {string} type
   * @param {string} value
   * @param {(value: string) => void} onChange
   * @returns {HTMLLabelElement}
   */
  labelled(text, type, value, onChange) {
    const label = document.createElement("label");
    label.className = "mcms-query-labelled";
    const input = document.createElement("input");
    input.type = type;
    input.value = value;
    if (type === "number") {
      input.min = "1";
    }
    input.addEventListener("input", () => onChange(input.value));
    label.append(text, input);
    return label;
  }

  /**
   * A button that does not submit forms.
   *
   * @param {string} text
   * @param {string} title
   * @param {() => void} onClick
   * @returns {HTMLButtonElement}
   */
  button(text, title, onClick) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = text;
    if (title) {
      button.title = title;
      if (text === "×") {
        button.setAttribute("aria-label", title);
      }
    }
    button.addEventListener("click", onClick);
    return button;
  }
}
