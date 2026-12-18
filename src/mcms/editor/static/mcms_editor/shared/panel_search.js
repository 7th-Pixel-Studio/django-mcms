// @ts-check
/**
 * A search field for a properties panel.
 *
 * The elements it filters carry ``data-search-label`` (the property's name);
 * only those are hidden or shown, whole, so a shown property keeps its value
 * fields. Elements with ``data-search-group`` (a group of properties, such as
 * a style state) are hidden when none of their properties is shown.
 * Everything else in the panel (the Data Context box, a style's identifier)
 * always stays.
 *
 * @module
 */

import { matchesSearch } from "../core/search.js";

/**
 * Mark ``element`` as a property the panel search filters by ``label``.
 *
 * @param {Element | null | undefined} element
 * @param {string} label
 */
export function markSearchable(element, label) {
  if (element instanceof HTMLElement) {
    element.dataset.searchLabel = label;
  }
}

/**
 * Show only the properties in ``container`` whose name matches ``text``.
 *
 * @param {Element} container
 * @param {string} text
 * @returns {{shown: number, total: number}}
 */
export function applyPanelSearch(container, text) {
  const items = /** @type {NodeListOf<HTMLElement>} */ (
    container.querySelectorAll("[data-search-label]")
  );
  let shown = 0;
  for (const item of items) {
    const match = matchesSearch(item.dataset.searchLabel ?? "", text);
    item.hidden = !match;
    shown += Number(match);
  }
  // Innermost groups first, so an outer group sees its inner groups hidden.
  const groups = /** @type {HTMLElement[]} */ ([
    ...container.querySelectorAll("[data-search-group]"),
  ]).reverse();
  for (const group of groups) {
    const inside = group.querySelectorAll("[data-search-label]");
    const visible = [...inside].some(
      (item) => !(/** @type {HTMLElement} */ (item).hidden),
    );
    group.hidden = inside.length > 0 && !visible;
  }
  return { shown, total: items.length };
}

/**
 * Add a search field at the top of ``panel`` that filters its properties.
 *
 * @param {HTMLElement} panel
 * @param {{value?: string, placeholder?: string, after?: Element | null, onSearch?: (text: string) => void}} [options]
 *   ``value``: the search to start with (kept between items);
 *   ``after``: put the field after this element (default: first);
 *   ``onSearch``: told the text after each change.
 * @returns {{input: HTMLInputElement, apply: () => void}} ``apply`` filters
 *   again (after the panel's content changed).
 */
export function addPanelSearch(panel, options = {}) {
  const wrapper = document.createElement("div");
  wrapper.className = "mcms-panel-search";

  const input = document.createElement("input");
  input.type = "search";
  input.placeholder = options.placeholder ?? "Search properties…";
  input.setAttribute("aria-label", input.placeholder);
  input.value = options.value ?? "";

  const empty = document.createElement("p");
  empty.className = "mcms-panel-search-empty";
  empty.textContent = "No property matches.";
  empty.hidden = true;

  wrapper.append(input, empty);
  if (options.after && options.after.parentElement === panel) {
    options.after.after(wrapper);
  } else {
    panel.prepend(wrapper);
  }

  const apply = () => {
    const { shown, total } = applyPanelSearch(panel, input.value);
    empty.hidden = !(input.value.trim() && total > 0 && shown === 0);
  };
  input.addEventListener("input", () => {
    apply();
    options.onSearch?.(input.value);
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && input.value) {
      event.stopPropagation();
      input.value = "";
      apply();
      options.onSearch?.("");
    }
  });
  apply();
  return { input, apply };
}
