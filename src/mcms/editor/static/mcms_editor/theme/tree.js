// @ts-check
/**
 * The theme tree: breakpoints, tokens and styles.
 *
 * @module
 */

import { getIdentifierLabel } from "../core/values.js";
import { currentTheme } from "./context.js";
import { openCreateStyleModal, openCreateTokenModal } from "./create.js";
import { openCreateAnimationModal, openCreateEffectModal } from "./motion.js";
import { displayThemeItemProperties, getRegistryItem } from "./properties.js";
import { state } from "./state.js";

/* --------------------------------------------------------------------------
 * Theme navigation
 * -------------------------------------------------------------------------- */

export function renderThemeTree() {
  const container = document.querySelector(".theme-tree");

  if (!container) {
    return;
  }

  container.innerHTML = "";

  const root = createThemeTreeItem("Theme", "theme");
  container.appendChild(root);

  // root.appendChild(createThemeTreeItem("General", "general"));

  root.appendChild(
    createThemeTreeBranch(
      "Breakpoints",
      "breakpoints",
      Object.keys(currentTheme().breakpoints ?? {}),
    ),
  );

  root.appendChild(
    createThemeTreeBranch(
      "Tokens",
      "tokens",
      Object.keys(currentTheme().tokens ?? {}),
      true,
    ),
  );

  const themeTokenDatalist = document.getElementById("theme-tokens");
  Object.keys(currentTheme().tokens ?? {}).forEach((tokenIdentifier) => {
    const token = getRegistryItem(currentTheme().tokens, tokenIdentifier);
    Object.entries(token).forEach(([key, valueType]) => {
      const split_key = key.replaceAll(".", "-");
      const full_identifier = `var(--${tokenIdentifier}-${split_key})`;
      const option = document.createElement("option");
      option.value = full_identifier;
      themeTokenDatalist.appendChild(option);
    });
  });

  const tknBtnDiv = document.createElement("div");
  tknBtnDiv.className = "render-tree-node-row";

  const addTokenButton = document.createElement("button");
  addTokenButton.type = "button";
  addTokenButton.textContent = "Add Token";
  addTokenButton.className = "add-property";
  addTokenButton.addEventListener("click", openCreateTokenModal);

  tknBtnDiv.appendChild(addTokenButton);
  root.appendChild(tknBtnDiv);

  root.appendChild(
    createThemeTreeBranch(
      "Styles",
      "styles",
      Object.keys(currentTheme().styles ?? {}),
    ),
  );

  const StyleBtnDiv = document.createElement("div");
  StyleBtnDiv.className = "render-tree-node-row";

  const addStyleButton = document.createElement("button");
  addStyleButton.type = "button";
  addStyleButton.textContent = "Add Style";
  addStyleButton.className = "add-property";
  addStyleButton.addEventListener("click", openCreateStyleModal);

  StyleBtnDiv.appendChild(addStyleButton);
  root.appendChild(StyleBtnDiv);

  // Animations (keyframes elements play) and effects (reusable styles).
  root.appendChild(
    createThemeTreeBranch(
      "Animations",
      "animations",
      Object.keys(currentTheme().animations ?? {}),
    ),
  );
  root.appendChild(addButtonRow("Add Animation", openCreateAnimationModal));
  root.appendChild(
    createThemeTreeBranch(
      "Effects",
      "effects",
      Object.keys(currentTheme().effects ?? {}),
    ),
  );
  root.appendChild(addButtonRow("Add Effect", openCreateEffectModal));
}

/**
 * A tree row with one "Add …" button.
 *
 * @param {string} text
 * @param {() => void} onClick
 * @returns {HTMLElement}
 */
function addButtonRow(text, onClick) {
  const row = document.createElement("div");
  row.className = "render-tree-node-row";
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.className = "add-property";
  button.addEventListener("click", onClick);
  row.appendChild(button);
  return row;
}

export function createThemeTreeItem(label, type, identifier = null) {
  const wrapper = document.createElement("div");
  wrapper.className = "render-tree-node";
  wrapper.dataset.itemType = type;
  wrapper.style.display = "block";

  if (identifier !== null) {
    wrapper.dataset.identifier = identifier;
  }

  const row = document.createElement("div");
  row.className = "render-tree-node-row";

  const button = document.createElement("button");
  button.type = "button";
  button.className = "render-tree-node-label";
  button.textContent = label;

  button.addEventListener("click", () => {
    selectThemeItem(type, identifier);
  });

  row.appendChild(button);
  wrapper.appendChild(row);

  return wrapper;
}

export function createThemeTreeBranch(
  label,
  type,
  identifiers,
  groupDottedIdentifiers = false,
) {
  identifiers = identifiers.sort((a, b) => a.localeCompare(b));
  const branch = createThemeTreeItem(label, type);

  const children = document.createElement("div");
  children.className = "render-tree-children";

  if (groupDottedIdentifiers) {
    renderGroupedIdentifiers(children, identifiers, type);
  } else {
    identifiers.forEach((identifier) => {
      children.appendChild(
        createThemeTreeItem(getIdentifierLabel(identifier), type, identifier),
      );
    });
  }

  branch.appendChild(children);

  const row = branch.querySelector(":scope > .render-tree-node-row");

  const toggle = document.createElement("button");
  toggle.type = "button";
  toggle.className = "render-tree-toggle";
  toggle.textContent = identifiers.length ? "▾" : "";
  toggle.disabled = identifiers.length === 0;

  toggle.addEventListener("click", (event) => {
    event.stopPropagation();

    const collapsed = children.hidden;
    children.hidden = !collapsed;
    toggle.textContent = collapsed ? "▾" : "▸";
  });

  row.prepend(toggle);

  return branch;
}

export function renderGroupedIdentifiers(container, identifiers, type) {
  const groups = {};

  identifiers.forEach((identifier) => {
    const parts = identifier.split(".");

    if (parts.length === 1) {
      if (!groups[""]) {
        groups[""] = [];
      }

      groups[""].push(identifier);
      return;
    }

    const group = parts.shift();

    if (!groups[group]) {
      groups[group] = [];
    }

    groups[group].push({
      identifier,
      label: parts.join("."),
    });
  });

  Object.entries(groups).forEach(([group, entries]) => {
    if (!group) {
      entries.forEach((identifier) => {
        container.appendChild(
          createThemeTreeItem(getIdentifierLabel(identifier), type, identifier),
        );
      });

      return;
    }

    const groupWrapper = document.createElement("div");
    groupWrapper.className = "render-tree-node";

    const row = document.createElement("div");
    row.className = "render-tree-node-row";

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "render-tree-toggle";
    toggle.textContent = "▾";

    const label = document.createElement("button");
    label.type = "button";
    label.className = "render-tree-node-label";
    label.textContent = group;

    const children = document.createElement("div");
    children.className = "render-tree-children";

    toggle.addEventListener("click", (event) => {
      event.stopPropagation();

      const collapsed = children.hidden;
      children.hidden = !collapsed;
      toggle.textContent = collapsed ? "▾" : "▸";
    });

    row.append(toggle, label);

    entries.forEach((entry) => {
      children.appendChild(
        createThemeTreeItem(entry.label, type, entry.identifier),
      );
    });

    groupWrapper.append(row, children);
    container.appendChild(groupWrapper);
  });
}

export function selectThemeItem(type, identifier) {
  state.selectedThemeItemType = type;
  state.selectedThemeItem = identifier;

  window.MCMS_THEME_EDITOR.selectedItem = {
    type,
    identifier,
  };

  updateThemeTreeSelection();
  displayThemeItemProperties(type, identifier);
}

export function updateThemeTreeSelection() {
  document.querySelectorAll(".render-tree-node").forEach((item) => {
    item.classList.toggle(
      "is-selected",
      /** @type {HTMLElement} */ (item).dataset.itemType ===
        state.selectedThemeItemType &&
        /** @type {HTMLElement} */ (item).dataset.identifier ===
          (state.selectedThemeItem ?? ""),
    );
  });
}

export { getIdentifierLabel };
