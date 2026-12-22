// @ts-check
/**
 * The Components panel: components and templates to add.
 *
 * @module
 */

import { nonEditableComponents } from "./context.js";
import { addNode, addTemplate } from "./operations.js";
import { state } from "./state.js";

/** The search words typed into the panel (kept when it is drawn again). */
let searchText = "";

/**
 * Draw the Components panel: a search field, then the components by
 * category and the templates, each in alphabetical order.
 */
export function renderComponentPanel() {
  const panel = document.querySelector(".component-list");

  if (!panel) {
    return;
  }

  panel.innerHTML = "";

  const search = document.createElement("input");
  search.type = "search";
  search.className = "component-search";
  search.placeholder = "Search components…";
  search.setAttribute("aria-label", "Search components and templates");
  search.value = searchText;
  panel.appendChild(search);

  const empty = document.createElement("p");
  empty.className = "component-search-empty";
  empty.textContent = "No component or template matches.";
  empty.hidden = true;

  /** @type {Record<string, {identifier: string, component: any, label: string}[]>} */
  const categories = {};

  Object.entries(window.MCMS_EDITOR.componentRegister).forEach(
    ([identifier, component]) => {
      if (nonEditableComponents.includes(identifier)) {
        return;
      }

      const category = component.metadata?.category ?? "Other";

      if (!categories[category]) {
        categories[category] = [];
      }

      categories[category].push({
        identifier,
        component,
        label:
          component.metadata?.label ?? component.metadata?.name ?? identifier,
      });
    },
  );

  Object.keys(categories)
    .sort(byText)
    .forEach((category) => {
      const components = categories[category].sort((a, b) =>
        byText(a.label, b.label),
      );
      const { element, grid } = categorySection(category);

      components.forEach(({ identifier, component, label }) => {
        const item = document.createElement("button");

        item.type = "button";
        item.className = "component-item";
        item.dataset.componentId = identifier;
        item.dataset.search = searchKey(
          label,
          identifier,
          category,
          component.metadata?.description,
        );

        item.addEventListener("click", () => {
          addNode(state.selectedNode.id, identifier);
        });

        const name = document.createElement("span");
        name.className = "component-item-name";
        name.textContent = label;

        item.appendChild(name);
        grid.appendChild(item);
      });

      panel.appendChild(element);
    });

  if (window.MCMS_EDITOR.templates?.length) {
    const { element, grid } = categorySection("Templates");

    window.MCMS_EDITOR.templates
      .map(templateChoice)
      .sort((a, b) => byText(a.name, b.name))
      .forEach((template) => {
        const item = document.createElement("button");

        item.type = "button";
        item.className = "component-item";
        item.dataset.templateId = template.id;
        item.dataset.search = searchKey(
          template.name,
          template.id,
          "templates",
          template.plugin,
          template.source,
        );
        item.title = template.plugin
          ? `${template.name} (from the ${template.plugin} plugin)`
          : template.source
            ? `${template.name} (from ${template.source})`
            : template.name;

        item.addEventListener("click", () => {
          addTemplate(state.selectedNode.id, template.id);
        });

        const name = document.createElement("span");
        name.className = "component-item-name";
        name.textContent = template.name;

        item.appendChild(name);

        if (template.plugin || template.source) {
          const source = document.createElement("small");
          source.className = "component-item-source";
          source.textContent = template.plugin || template.source;
          item.appendChild(source);
        }

        grid.appendChild(item);
      });

    panel.appendChild(element);
  }

  panel.appendChild(empty);

  const filter = () => {
    searchText = search.value;
    const visible = filterComponentItems(panel, searchText);
    empty.hidden = visible > 0;
  };
  search.addEventListener("input", filter);
  filter();
}

/**
 * A category: its heading and the grid its items go into.
 *
 * @param {string} title
 */
function categorySection(title) {
  const element = document.createElement("div");
  element.className = "component-category";

  const heading = document.createElement("h3");
  heading.className = "component-category-title";
  heading.textContent = title;

  const grid = document.createElement("div");
  grid.className = "component-category-grid";

  element.append(heading, grid);
  return { element, grid };
}

/**
 * Show only the items whose words contain every word typed, and the
 * categories that still have one.
 *
 * @param {Element} panel
 * @param {string} text
 * @returns {number} How many items are shown.
 */
export function filterComponentItems(panel, text) {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  let shown = 0;
  for (const category of panel.querySelectorAll(".component-category")) {
    let inCategory = 0;
    for (const item of category.querySelectorAll(".component-item")) {
      const key = /** @type {HTMLElement} */ (item).dataset.search ?? "";
      const match = words.every((word) => key.includes(word));
      /** @type {HTMLElement} */ (item).hidden = !match;
      inCategory += Number(match);
    }
    /** @type {HTMLElement} */ (category).hidden = inCategory === 0;
    shown += inCategory;
  }
  return shown;
}

/**
 * The text an item is found by (lower case).
 *
 * @param {...(string | undefined)} parts
 */
function searchKey(...parts) {
  return parts.filter(Boolean).join(" ").replaceAll("_", " ").toLowerCase();
}

/**
 * Alphabetical order, ignoring case.
 *
 * @param {string} a
 * @param {string} b
 */
function byText(a, b) {
  return a.localeCompare(b, undefined, { sensitivity: "base" });
}

/**
 * A template offered by the editor: ``{id, name, plugin, source}``
 * (``plugin`` names the plugin a template comes from; ``source`` what else it
 * comes from, such as "Business theme"; both are empty for built-in
 * templates). Plain strings (an identifier) are accepted too.
 *
 * @param {string | {id: string, name?: string, plugin?: string, source?: string}} entry
 * @returns {{id: string, name: string, plugin: string, source: string}}
 */
export function templateChoice(entry) {
  if (typeof entry === "string") {
    return { id: entry, name: entry, plugin: "", source: "" };
  }
  return {
    id: entry.id,
    name: entry.name || entry.id,
    plugin: entry.plugin || "",
    source: entry.source || "",
  };
}
