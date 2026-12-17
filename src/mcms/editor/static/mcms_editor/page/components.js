// @ts-check
/**
 * The Components panel: components and templates to add.
 *
 * @module
 */

import { nonEditableComponents } from "./context.js";
import { addNode, addTemplate } from "./operations.js";
import { state } from "./state.js";

export function renderComponentPanel() {
  const panel = document.querySelector(".component-list");

  if (!panel) {
    return;
  }

  panel.innerHTML = "";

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
      });
    },
  );

  Object.entries(categories).forEach(([category, components]) => {
    const categoryElement = document.createElement("div");
    categoryElement.className = "component-category";

    const heading = document.createElement("h3");
    heading.className = "component-category-title";
    heading.textContent = category;

    const grid = document.createElement("div");
    grid.className = "component-category-grid";

    components.forEach(({ identifier, component }) => {
      const item = document.createElement("button");

      item.type = "button";
      item.className = "component-item";
      item.dataset.componentId = identifier;

      item.addEventListener("click", () => {
        addNode(state.selectedNode.id, identifier);
      });

      const name = document.createElement("span");
      name.className = "component-item-name";
      name.textContent =
        component.metadata?.label ?? component.metadata?.name ?? identifier;

      item.appendChild(name);
      grid.appendChild(item);
    });

    categoryElement.appendChild(heading);
    categoryElement.appendChild(grid);
    panel.appendChild(categoryElement);
  });

  if (window.MCMS_EDITOR.templates) {
    const categoryElement = document.createElement("div");
    categoryElement.className = "component-category";

    const heading = document.createElement("h3");
    heading.className = "component-category-title";
    heading.textContent = "Templates";

    const grid = document.createElement("div");
    grid.className = "component-category-grid";

    window.MCMS_EDITOR.templates.forEach((entry) => {
      const template = templateChoice(entry);
      const item = document.createElement("button");

      item.type = "button";
      item.className = "component-item";
      item.dataset.templateId = template.id;
      item.title = template.plugin
        ? `${template.name} (from the ${template.plugin} plugin)`
        : template.name;

      item.addEventListener("click", () => {
        addTemplate(state.selectedNode.id, template.id);
      });

      const name = document.createElement("span");
      name.className = "component-item-name";
      name.textContent = template.name;

      item.appendChild(name);

      if (template.plugin) {
        const source = document.createElement("small");
        source.className = "component-item-source";
        source.textContent = template.plugin;
        item.appendChild(source);
      }

      grid.appendChild(item);
    });

    categoryElement.appendChild(heading);
    categoryElement.appendChild(grid);
    panel.appendChild(categoryElement);
  }
}

/**
 * A template offered by the editor: ``{id, name, plugin}`` (``plugin`` is
 * empty for built-in templates). Plain strings (an identifier) are accepted
 * too.
 *
 * @param {string | {id: string, name?: string, plugin?: string}} entry
 * @returns {{id: string, name: string, plugin: string}}
 */
export function templateChoice(entry) {
  if (typeof entry === "string") {
    return { id: entry, name: entry, plugin: "" };
  }
  return {
    id: entry.id,
    name: entry.name || entry.id,
    plugin: entry.plugin || "",
  };
}
