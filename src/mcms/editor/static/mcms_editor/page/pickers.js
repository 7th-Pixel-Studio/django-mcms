// @ts-check
/**
 * Pickers in the Properties panel: data expressions for text fields, and
 * theme tokens for style values.
 *
 * @module
 */

import { paginationKeys } from "../core/data.js";
import { dataChoices, insertAt } from "../core/tree.js";
import { cssCustomProperties, tokenValues } from "../core/tokens.js";
import { themeCSS } from "./canvas.js";

/**
 * Add a "Insert data" menu after a text field, when the node can read data
 * (it or an ancestor has a data context). Choosing an expression inserts it
 * at the cursor.
 *
 * @param {HTMLElement} field The field's container.
 * @param {HTMLInputElement | HTMLTextAreaElement} input
 * @param {string} nodeId
 */
export function attachDataPicker(field, input, nodeId) {
  const choices = dataChoices(
    nodeId,
    window.MCMS_EDITOR.nodes,
    window.MCMS_EDITOR.parentMapping,
    window.MCMS_EDITOR.dataMapping ?? {},
    window.MCMS_EDITOR.pagePath ?? null,
  );
  if (choices.length === 0) {
    return;
  }

  const select = document.createElement("select");
  select.className = "mcms-data-picker";
  select.setAttribute("aria-label", "Insert data");

  const prompt = document.createElement("option");
  prompt.value = "";
  prompt.textContent = "Insert data…";
  select.appendChild(prompt);

  /** @type {Map<string, HTMLOptGroupElement>} */
  const groups = new Map();
  for (const choice of choices) {
    let group = groups.get(choice.group);
    if (!group) {
      group = document.createElement("optgroup");
      group.label = choice.group;
      groups.set(choice.group, group);
      select.appendChild(group);
    }
    const option = document.createElement("option");
    option.value = choice.expression;
    option.textContent = choice.label;
    option.title = choice.expression;
    group.appendChild(option);
  }

  // Remember the cursor: choosing from the menu moves the focus away.
  let start = /** @type {number | null} */ (null);
  let end = /** @type {number | null} */ (null);
  const remember = () => {
    start = input.selectionStart;
    end = input.selectionEnd;
  };
  input.addEventListener("keyup", remember);
  input.addEventListener("pointerup", remember);
  input.addEventListener("blur", remember);

  select.addEventListener("change", () => {
    if (!select.value) {
      return;
    }
    const result = insertAt(input.value, select.value, start, end);
    input.value = result.value;
    select.value = "";
    input.focus();
    input.setSelectionRange(result.caret, result.caret);
    start = end = result.caret;
    // Saved like typing.
    input.dispatchEvent(new Event("input", { bubbles: true }));
  });

  field.appendChild(select);
}

/**
 * Offer the page's pagination keys for a navigation button's ``data-key``:
 * the key is a name (``destinations``), not a data expression, so the Insert
 * data menu would only offer wrong values.
 *
 * Choosing a key replaces the field's value.
 *
 * @param {HTMLElement} field The field's container.
 * @param {HTMLInputElement} input
 * @param {string} nodeId
 */
export function attachPaginationKeyPicker(field, input, nodeId) {
  const keys = paginationKeys(
    nodeId,
    window.MCMS_EDITOR.nodes,
    window.MCMS_EDITOR.parentMapping,
  );

  const select = document.createElement("select");
  select.className = "mcms-data-picker";
  select.setAttribute("aria-label", "Choose a pagination key");
  select.appendChild(
    new Option(
      keys.length ? "Choose a paginated context…" : "No context is paginated",
      "",
    ),
  );
  for (const [key, label] of keys) {
    select.appendChild(new Option(label, key));
  }
  select.disabled = keys.length === 0;
  select.addEventListener("change", () => {
    if (!select.value) {
      return;
    }
    input.value = select.value;
    select.value = "";
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
  });
  field.appendChild(select);
}

/** The theme's custom properties, read once from the canvas CSS. */
let tokenNames = /** @type {string[] | null} */ (null);

/**
 * Offer theme tokens (``var(--…)``) for the style values edited inside
 * ``container``: when a value field gets the focus, its suggestion list is
 * filled with the tokens that suit its property, best first.
 *
 * @param {HTMLElement} container The style editor's element.
 */
export function attachTokenPicker(container) {
  tokenNames ??= cssCustomProperties(themeCSS);
  if (tokenNames.length === 0) {
    return;
  }
  // In the body: the style editor redraws its own content.
  let list = document.getElementById("mcms-token-values");
  if (!list) {
    list = document.createElement("datalist");
    list.id = "mcms-token-values";
    document.body.appendChild(list);
  }
  const suggestions = list;

  container.addEventListener("focusin", (event) => {
    const input = /** @type {HTMLInputElement} */ (event.target);
    if (
      !input.matches?.("input.mcms-object-editor-input") ||
      input.type !== "text"
    ) {
      return;
    }
    const row = input.closest(".mcms-object-editor-row");
    const key = /** @type {HTMLInputElement | null} */ (
      row?.querySelector(":scope > .mcms-object-editor-key")
    );
    const property = key?.value ?? "";
    suggestions.replaceChildren(
      ...tokenValues(property, tokenNames ?? []).map((value) => {
        const option = document.createElement("option");
        option.value = value;
        return option;
      }),
    );
    input.setAttribute("list", suggestions.id);
  });
}
