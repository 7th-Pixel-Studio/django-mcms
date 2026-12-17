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

    window.MCMS_EDITOR.templates.forEach((template) => {
      const item = document.createElement("button");

      item.type = "button";
      item.className = "component-item";
      item.dataset.templateId = template;

      item.addEventListener("click", () => {
        addTemplate(state.selectedNode.id, template);
      });

      const name = document.createElement("span");
      name.className = "component-item-name";
      name.textContent = template;

      item.appendChild(name);
      grid.appendChild(item);
    });

    categoryElement.appendChild(heading);
    categoryElement.appendChild(grid);
    panel.appendChild(categoryElement);
  }
}
