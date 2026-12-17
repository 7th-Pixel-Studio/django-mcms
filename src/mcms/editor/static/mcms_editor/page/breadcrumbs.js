// @ts-check
/**
 * Breadcrumbs: the path from the root to the selected element, above the
 * canvas. Each step selects that element.
 *
 * @module
 */

import { ancestorPath, nodeLabel } from "../core/tree.js";
import { selectNodeById } from "./selection.js";

/** Render the path to ``nodeId`` (or clear it). */
export function renderBreadcrumbs(
  /** @type {string | null | undefined} */ nodeId,
) {
  const nav = document.getElementById("mcms-breadcrumbs");
  if (!nav) {
    return;
  }
  const list = document.createElement("ol");
  const path = ancestorPath(window.MCMS_EDITOR.parentMapping, nodeId);

  path.forEach((id, index) => {
    const node = window.MCMS_EDITOR.nodes[id];
    if (!node) {
      return;
    }
    const item = document.createElement("li");
    const component = window.MCMS_EDITOR.componentRegister[node.component_id];
    const isRoot = id === window.MCMS_EDITOR.rootNode;
    // The kind of element (Section, Heading…); its text is in the tooltip.
    const label = isRoot
      ? nodeLabel(node, component, true)
      : (component?.metadata?.label ?? node.component_id);
    item.title = nodeLabel(node, component, isRoot);
    if (index === path.length - 1) {
      const current = document.createElement("span");
      current.textContent = label;
      current.setAttribute("aria-current", "location");
      item.appendChild(current);
    } else {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      button.addEventListener("click", () => selectNodeById(id));
      item.appendChild(button);
    }
    list.appendChild(item);
  });

  nav.replaceChildren(list);
}
