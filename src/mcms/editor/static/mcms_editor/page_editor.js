let selectedNode = null;
let selectedNodeType = null;
let activeTab = "properties";
let draggedNodeId = null;
let dropTarget = null;

const updateTimers = new Map();

const nonEditableComponents = ["empty"];

const pageId = JSON.parse(document.getElementById("mcms-page-id").textContent);

const nodes = JSON.parse(
  document.getElementById("mcms-editor-nodes").textContent,
);

const dataContextTypes = JSON.parse(
  document.getElementById("mcms-data-context-types").textContent,
);

const published = JSON.parse(
  document.getElementById("mcms-editor-published").textContent,
);

const componentRegister = JSON.parse(
  document.getElementById("mcms-editor-components").textContent,
);

const childrenMapping = JSON.parse(
  document.getElementById("mcms-editor-children-mapping").textContent,
);

const parentMapping = JSON.parse(
  document.getElementById("mcms-editor-parent-mapping").textContent,
);

const rootNode = JSON.parse(
  document.getElementById("mcms-editor-root-node").textContent,
);

const treeOperationUrl = JSON.parse(
  document.getElementById("mcms-editor-tree-operation").textContent,
);

const dataMapping = JSON.parse(
  document.getElementById("mcms-editor-data-mapping").textContent,
);

const templates = JSON.parse(
  document.getElementById("mcms-editor-templates").textContent,
);

const layoutOptions = JSON.parse(
  document.getElementById("mcms-layout-options").textContent,
);

const selectedLayout = JSON.parse(
  document.getElementById("mcms-selected-layout").textContent,
);

const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

const filePicker = new FilePicker({
  url: "/admin/files/picker/",
  uploadUrl: "/admin/files/picker/upload/",
  category: "image",

  onSelect(file) {
    selectedNode.values["src"] = file.url;
    updateCanvasNode(selectedNode, "src");
  },
});

window.MCMS_EDITOR = {
  nodes: nodes,
  componentRegister: componentRegister,
  templates: templates,
  childrenMapping: childrenMapping,
  parentMapping: parentMapping,
  rootNode: rootNode,
  published: published,
  treeOperationUrl: treeOperationUrl,
  dataMapping: dataMapping,
  selectedLayout: selectedLayout,
};

const layoutSelector = document.getElementById("layout-selector");
if (layoutSelector) {
  layoutSelector.value = selectedLayout;
  layoutOptions.forEach(layoutOption => {
    let option = document.createElement("option");
    option.value = layoutOption;
    option.textContent = layoutOption;
    layoutSelector.appendChild(option);
  })


  layoutSelector.addEventListener("change", (event) => {
    window.MCMS_EDITOR.selectedLayout = event.target.value;
  })
}

const iframe = document.getElementById("mcms-editor-canvas");
let canvasDocument = null;

const themeCSS = JSON.parse(
  document.getElementById("mcms-editor-theme").textContent,
);
const html = JSON.parse(
  document.getElementById("mcms-editor-html").textContent,
);

const viewportButtons = document.querySelectorAll("[data-viewport]");

viewportButtons.forEach((button) => {
  button.addEventListener("click", () => {
    setViewport(button.dataset.viewport);
  });
});

const saveButton = document.getElementById("action-save");
const publishButton = document.getElementById("action-publish");
publishButton.disabled = window.MCMS_EDITOR.published;

saveButton.addEventListener("click", () => {
  performTreeOperation({
    operation: "save",
    nodes: window.MCMS_EDITOR.nodes,
    children: window.MCMS_EDITOR.childrenMapping,
    parents: window.MCMS_EDITOR.parentMapping
  });
});

publishButton.addEventListener("click", () => {
  performTreeOperation({
    operation: "publish",
    nodes: window.MCMS_EDITOR.nodes,
    children: window.MCMS_EDITOR.childrenMapping,
    parents: window.MCMS_EDITOR.parentMapping,
  });
});

function setViewport(viewport) {
  const widths = {
    desktop: "100%",
    tablet: "768px",
    mobile: "375px",
  };

  const width = widths[viewport];

  if (!width) {
    return;
  }

  iframe.style.width = width;

  viewportButtons.forEach((button) => {
    button.classList.toggle("is-active", button.dataset.viewport === viewport);
  });
}

// Initialization Functions
setViewport("desktop");
initializeTabs();
renderComponentPanel();
renderTree();
renderCanvas(html);
iframe.addEventListener("load", initializeCanvas);

function renderCanvas(html) {
  const documentHTML = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <style>
            ${themeCSS}
        </style>
        <style>
        .canvas-iframe [id] {
          cursor: pointer !important;
        }

        .canvas-iframe [id]:hover {
          outline: 1px dashed #999;
          outline-offset: -1px;
        }

        .canvas-iframe [id].mcms-editor-selected {
          outline: 2px solid #2563eb;
          outline-offset: -2px;
        }

        .canvas-iframe .mcms-editor-disabled {
          opacity: 0.6;
        }
      </style>
    </head>
    <body>
        <div class="root canvas-iframe">
            ${html}
        </div>
    </body>
    </html>
  `;

  iframe.srcdoc = documentHTML;
}

function initializeCanvas() {
  canvasDocument = iframe.contentDocument;

  const canvas = canvasDocument.querySelector(".canvas-iframe");

  if (!canvas) {
    return;
  }

  canvas.addEventListener(
    "click",
    (event) => {
      event.preventDefault();
      event.stopPropagation();
    },
    true,
  );

  canvas.addEventListener(
    "pointerdown",
    (event) => {
      const element = event.target.closest("[id]");

      if (!element || !canvas.contains(element)) {
        return;
      }

      event.preventDefault();
      event.stopPropagation();

      selectNode(element, element.id);
    },
    true,
  );
}

function initializeTabs() {
  tabs = document.querySelector(".editor-tabs");

  tabs.addEventListener("click", (event) => {
    const element = event.target.closest("button");

    if (!element || !tabs.contains(element)) {
      return;
    }

    activateTab(element.dataset.tab);
  });
}

function findNode(nodes, nodeId) {
  if (!nodes || !nodeId) {
    return null;
  }
  if (!nodes) {
    return null;
  }
  return nodes[nodeId] ?? null;
}

function selectNode(element, nodeId) {
  if (!canvasDocument) {
    return;
  }

  canvasDocument.querySelectorAll(".mcms-editor-selected").forEach((node) => {
    node.classList.remove("mcms-editor-selected");
  });

  if (element) {
    element.classList.add("mcms-editor-selected");
  }

  const node = findNode(window.MCMS_EDITOR.nodes, nodeId);

  if (!node) {
    console.warn("RenderNode not found:", nodeId);
    return;
  }

  selectedNode = node;
  selectedNodeType = node.component_id;

  if (nodeId !== window.MCMS_EDITOR.rootNode) {
    activateTab("properties");
  }
  displayNodeProperties(node);

  updateTreeSelection();
  if (element) {
    focusCanvasNode(nodeId);
  }
  focusTreeNode(nodeId);
}

function displayNodeProperties(node) {
  const panel = document.querySelector(".properties-panel");

  if (!panel) {
    return;
  }

  panel.innerHTML = "";

  const component = window.MCMS_EDITOR.componentRegister[node.component_id];

  if (!component) {
    console.warn("Component definition not found:", node.component_id);
    return;
  }

  const title = document.createElement("div");
  title.textContent = node.component_id.toUpperCase();

  panel.appendChild(title);

  renderDataContextEditor(panel, node);

  Object.entries(component.fields).forEach(([name, params]) => {
    const type = params.type;
    const field = document.createElement("div");
    field.className = "property-field";

    const label = document.createElement("label");
    label.textContent = name;

    const input = createFieldInput(component, name, type, node.values[name]);

    input.addEventListener("input", () => {
      if (type === "boolean") {
        node.values[name] = input.checked;
      } else if (type === "integer") {
        node.values[name] = input.value === "" ? null : Number(input.value);
      } else {
        node.values[name] = input.value;
      }

      updateCanvasNode(node, name);
    });

    field.appendChild(label);

    if (
      (node.component_id === "image" ||
        node.component_id === "video" ||
        node.component_id === "audio") &&
      name === "src"
    ) {
      const imgBtn = document.createElement("button");
      imgBtn.type = "button";
      imgBtn.textContent = "Select " + node.component_id;
      imgBtn.id = "select-image";
      imgBtn.addEventListener("click", () => {
        if (node.component_id === "image") {
          filePicker.category = "image";
          filePicker.open();
        } else if (node.component_id === "video") {
          filePicker.category = "video";
          filePicker.open();
        } else if (node.component_id === "audio") {
          filePicker.category = "audio";
          filePicker.open();
        }
      });
      field.appendChild(imgBtn);
    }

    field.appendChild(input);

    panel.appendChild(field);
  });

  const styleField = document.createElement("fieldset");
  // styleField.className = "property-field";

  const styleEditor = new ObjectEditor(styleField, "Style", {
    value: node.style ?? {},

    onChange: (updatedProperties, immediate = false) => {
      // Keep your existing editor state synchronized.
      node.style = updatedProperties;
      updateCanvasNode(node, "style", immediate);
    },

    onError: (error) => {
      console.error("Failed to update style properties.", error);
    },
  });

  panel.appendChild(styleField);
}

function createFieldInput(component, name, type, value) {
  if (type === "text") {
    const input = document.createElement("input");
    input.type = "text";
    input.value = value ?? "";

    if (name == "id") {
      input.readOnly = true;
      input.disabled = true;
    }

    return input;
  }

  if (type === "long_text") {
    const input = document.createElement("textarea");
    input.value = value ?? "";

    return input;
  }

  if (type === "integer") {
    const input = document.createElement("input");
    input.type = "number";
    input.value = value ?? "";

    return input;
  }

  if (type === "boolean") {
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = Boolean(value);

    return input;
  }

  if (type === "choice") {
    const select = document.createElement("select");

    const options = component.fields[name]?.choices;

    if (!options) {
      console.warn(
        `No html_tag options found for choice field: ${component.metadata?.identifier}.${name}}`,
      );
      return select;
    }

    Object.entries(options).forEach(([optionValue, optionLabel]) => {
      const option = document.createElement("option");

      option.value = optionValue;
      option.textContent = optionLabel;
      option.selected = String(value) =is string(optionValue);

      select.appendChild(option);
    });

    return select;
  }

  const input = document.createElement("textarea");
  input.value = value ?? "";
  console.warn(
    `Unknown field type: ${type} for field: ${component.metadata?.identifier}.${name}`,
  );

  return input;
}

function resolveHtmlTag(node) {
  const component = window.MCMS_EDITOR.componentRegister[node.component_id];

  if (!component || !component.html_tag) {
    return null;
  }

  for (const [fieldName, options] of Object.entries(component.html_tag)) {
    const value = node.values[fieldName];

    if (value !== undefined && options[value]) {
      return options[value];
    }
  }

  return null;
}

function updateCanvasNode(node, fieldName, immediate = false) {
  const element = getCanvasNode(node.id);

  if (!element) {
    return;
  }

  const component = window.MCMS_EDITOR.componentRegister[node.component_id];

  if (!component) {
    return;
  }

  const fieldType = component.fields[fieldName];

  // HTML tag changed
  if (component.html_tag?.[fieldName]) {
    updateCanvasTag(element, node, component);
    return;
  }

  // HTML attribute changed
  const attributeName = component.attribute_fields?.[fieldName];

  if (attributeName) {
    updateCanvasAttribute(
      element,
      attributeName,
      fieldType.type,
      node.values[fieldName],
      node,
    );
    return;
  }

  // Content changed
  if (component.content_field === fieldName) {
    element.textContent = node.values[fieldName] ?? "";
    node.values[component.content_field] = element.textContent;
    updateNode(
      node.id,
      node.values,
      node.data_context,
      node.style ?? null,
      immediate,
    );
  }

  if (fieldName === "style") {
    const styleObject = node.style ?? {};
    updateNode(node.id, node.values, node.data_context, styleObject, immediate);
  }
}

function updateCanvasAttribute(element, attributeName, fieldType, value, node) {
  if (fieldType === "boolean") {
    if (value) {
      element.setAttribute(attributeName, "");
    } else {
      element.removeAttribute(attributeName);
    }

    return;
  }

  if (value === undefined || value === null) {
    element.removeAttribute(attributeName);
    return;
  }

  element.setAttribute(attributeName, String(value));
  node.values[attributeName] = value;
  updateNode(node.id, node.values, node.data_context, node.style ?? null);
}

function updateCanvasTag(element, node) {
  if (!canvasDocument) {
    return;
  }
  const tag = resolveHtmlTag(node);

  if (tag && element.tagName.toLowerCase() !== tag.toLowerCase()) {
    const newElement = canvasDocument.createElement(tag);

    // Preserve the attributes currently on the element.
    for (const attribute of element.attributes) {
      newElement.setAttribute(attribute.name, attribute.value);
    }

    // Preserve the existing children/content.
    while (element.firstChild) {
      newElement.appendChild(element.firstChild);
    }

    element.replaceWith(newElement);

    element = newElement;

    element.classList.add("mcms-editor-selected");
  }
}

function initializeCanvas() {
  canvasDocument = iframe.contentDocument;

  const canvas = canvasDocument.querySelector(".canvas-iframe");

  if (!canvas) {
    return;
  }

  canvas.addEventListener(
    "click",
    (event) => {
      event.preventDefault();
      event.stopPropagation();
    },
    true,
  );

  canvas.addEventListener(
    "pointerdown",
    (event) => {
      const element = event.target.closest("[id]");

      if (!element || !canvas.contains(element)) {
        return;
      }

      event.preventDefault();
      event.stopPropagation();
      selectNode(element, element.id);
    },
    true,
  );
}

function getCanvasNode(nodeId) {
  if (!canvasDocument) {
    return null;
  }
  return canvasDocument.getElementById(nodeId);
}

function renderComponentPanel() {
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
        addNode(selectedNode.id, identifier);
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
        addTemplate(selectedNode.id, template);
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

function selectNodeById(nodeId) {
  const node = window.MCMS_EDITOR.nodes[nodeId];

  if (!node) {
    return;
  }

  const element = getCanvasNode(nodeId);

  if (!element && nodeId !== window.MCMS_EDITOR.rootNode) {
    return;
  }

  selectNode(element, nodeId);
}

function renderTree() {
  const container = document.querySelector(".render-tree");

  if (!container) {
    return;
  }

  container.innerHTML = "";
  container.appendChild(renderTreeNode(window.MCMS_EDITOR.rootNode), 0, 1);
  updateTreeSelection();
}

function renderTreeNode(nodeId, nodeIndex, childrenMax) {
  const node = window.MCMS_EDITOR.nodes[nodeId];

  if (!node) {
    return document.createDocumentFragment();
  }

  const wrapper = document.createElement("div");
  wrapper.className = "render-tree-node";
  wrapper.dataset.nodeId = nodeId;

  const row = document.createElement("div");
  row.className = "render-tree-node-row";

  // Make row Draggable
  if (nodeId !== window.MCMS_EDITOR.rootNode) {
    row.draggable = true;
    row.dataset.nodeId = nodeId;
    row.addEventListener("dragstart", handleDragStart);
    row.addEventListener("dragend", handleDragEnd);
  }
  row.addEventListener("dragover", handleDragOver);
  row.addEventListener("drop", handleDrop);
  row.addEventListener("dragleave", handleDragLeave);

  const label = document.createElement("button");
  label.type = "button";
  label.className = "render-tree-node-label";
  label.textContent = getNodeLabel(node);

  label.addEventListener("click", () => {
    selectNodeById(nodeId);
  });

  row.appendChild(label);

  row.appendChild(createTreeControls(nodeId, nodeIndex, childrenMax));

  wrapper.appendChild(row);

  const children = window.MCMS_EDITOR.childrenMapping[nodeId] ?? [];

  if (children.length) {
    // Add dropdown Button
    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "render-tree-toggle";
    toggle.textContent = children.length ? "▾" : "";
    toggle.disabled = !children.length;

    toggle.addEventListener("click", (event) => {
      event.stopPropagation();

      const childrenContainer = wrapper.querySelector(
        ":scope > .render-tree-children",
      );

      if (!childrenContainer) {
        return;
      }

      const collapsed = childrenContainer.hidden;

      childrenContainer.hidden = !collapsed;
      toggle.textContent = collapsed ? "▾" : "▸";
    });

    row.prepend(toggle);

    const childrenContainer = document.createElement("div");
    childrenContainer.className = "render-tree-children";
    let index = 0;

    children.forEach((childId) => {
      childrenContainer.appendChild(
        renderTreeNode(childId, index, children.length),
      );
      index = index + 1;
    });

    wrapper.appendChild(childrenContainer);
  }

  return wrapper;
}

function handleDragStart(event) {
  draggedNodeId = event.currentTarget.dataset.nodeId;

  event.dataTransfer.effectAllowed = "move";
  event.dataTransfer.setData("text/plain", draggedNodeId);

  event.currentTarget.classList.add("is-dragging");
}

function handleDragOver(event) {
  event.preventDefault();

  if (!draggedNodeId) {
    return;
  }

  const targetRow = event.currentTarget;
  const targetNodeId = targetRow.dataset.nodeId;

  if (!targetNodeId) {
    return;
  }

  // Cannot drop onto itself.
  if (targetNodeId === draggedNodeId) {
    clearDropTarget();
    event.dataTransfer.dropEffect = "none";
    return;
  }

  // Cannot move a node into one of its descendants.
  if (isDescendant(draggedNodeId, targetNodeId)) {
    clearDropTarget();
    event.dataTransfer.dropEffect = "none";
    return;
  }

  const targetNode = window.MCMS_EDITOR.nodes[targetNodeId];

  if (!targetNode) {
    return;
  }

  let position = getDropPosition(event, targetRow);

  // The root can only be a parent.
  if (targetNodeId === window.MCMS_EDITOR.rootNode) {
    position = "inside";
  }

  setDropTarget(targetRow, targetNodeId, position);

  event.dataTransfer.dropEffect = "move";
}

function handleDrop(event) {
  event.preventDefault();

  if (!draggedNodeId) {
    return;
  }

  const targetRow = event.currentTarget;
  const targetNodeId = targetRow.dataset.nodeId;

  if (!targetNodeId) {
    return;
  }

  if (targetNodeId === draggedNodeId) {
    return;
  }

  if (isDescendant(draggedNodeId, targetNodeId)) {
    return;
  }

  const position = getDropPosition(event, targetRow);

  dropTarget = {
    nodeId: targetNodeId,
    position:
      targetNodeId === window.MCMS_EDITOR.rootNode ? "inside" : position,
  };

  performDropOperation();
}

function handleDragLeave(event) {
  const row = event.currentTarget;

  // Ignore dragleave events caused by moving between
  // children inside the row.
  if (row.contains(event.relatedTarget)) {
    return;
  }

  if (dropTarget?.nodeId === row.dataset.nodeId) {
    clearDropTarget();
  }
}

async function performDropOperation() {
  if (!draggedNodeId || !dropTarget) {
    return;
  }

  const sourceNodeId = draggedNodeId;
  const targetNodeId = dropTarget.nodeId;
  const position = dropTarget.position;

  const sourceParentId = window.MCMS_EDITOR.parentMapping[sourceNodeId] ?? null;

  const targetParentId = window.MCMS_EDITOR.parentMapping[targetNodeId] ?? null;

  try {
    if (position === "inside") {
      await performTreeOperation({
        operation: "move",
        nodeId: sourceNodeId,
        newParentId: targetNodeId,
      });

      return;
    }

    /*
     * BEFORE / AFTER
     *
     * The target's parent becomes the new parent of the dragged node.
     *
     * If the source already has the same parent, we only need reorder().
     */
    if (sourceParentId === targetParentId) {
      const siblings = window.MCMS_EDITOR.childrenMapping[targetParentId] ?? [];

      const sourceIndex = siblings.indexOf(sourceNodeId);
      const targetIndex = siblings.indexOf(targetNodeId);

      if (sourceIndex === -1 || targetIndex === -1) {
        return;
      }

      let newIndex;

      if (position === "before") {
        newIndex = targetIndex;

        // Removing the source shifts the target one position left.
        if (sourceIndex < targetIndex) {
          newIndex -= 1;
        }
      } else {
        // AFTER
        newIndex = targetIndex + 1;

        if (sourceIndex < targetIndex) {
          newIndex -= 1;
        }
      }

      await performTreeOperation({
        operation: "reorder",
        nodeId: sourceNodeId,
        index: newIndex,
      });

      return;
    }

    /*
     * Different parents.
     *
     * move() changes the parent first. After the server responds,
     * the node is now part of the target parent's children.
     *
     * We can then reorder it into the desired position.
     */
    const result = await performTreeOperation({
      operation: "move",
      nodeId: sourceNodeId,
      newParentId: targetParentId,
    });

    if (!result) {
      return;
    }

    const siblings = window.MCMS_EDITOR.childrenMapping[targetParentId] ?? [];

    const targetIndex = siblings.indexOf(targetNodeId);

    if (targetIndex === -1) {
      return;
    }

    let newIndex = position === "before" ? targetIndex : targetIndex + 1;

    await performTreeOperation({
      operation: "reorder",
      nodeId: sourceNodeId,
      index: newIndex,
    });
  } finally {
    clearDragState();
  }
}

function handleDragEnd(event) {
  clearDragState();
}

function setDropTarget(element, nodeId, position) {
  clearDropTarget();

  dropTarget = {
    nodeId,
    position,
  };

  if (position === "before") {
    element.classList.add("is-drop-before");
  } else if (position === "after") {
    element.classList.add("is-drop-after");
  } else {
    element.classList.add("is-drop-inside");
  }
}

function clearDropTarget() {
  document
    .querySelectorAll(
      ".render-tree-node-row.is-drop-before, " +
        ".render-tree-node-row.is-drop-after, " +
        ".render-tree-node-row.is-drop-inside",
    )
    .forEach((element) => {
      element.classList.remove(
        "is-drop-before",
        "is-drop-after",
        "is-drop-inside",
      );
    });

  dropTarget = null;
}

function clearDragState() {
  document
    .querySelectorAll(".render-tree-node-row.is-dragging")
    .forEach((element) => {
      element.classList.remove("is-dragging");
    });

  clearDropTarget();

  draggedNodeId = null;
}

function getDropPosition(event, element) {
  const rect = element.getBoundingClientRect();
  const y = event.clientY - rect.top;
  const ratio = y / rect.height;

  if (ratio < 0.25) {
    return "before";
  }

  if (ratio > 0.75) {
    return "after";
  }

  return "inside";
}

function isDescendant(draggedNodeId, targetNodeId) {
  const children = window.MCMS_EDITOR.childrenMapping[draggedNodeId] ?? [];

  for (const childId of children) {
    if (childId === targetNodeId) {
      return true;
    }

    if (isDescendant(childId, targetNodeId)) {
      return true;
    }
  }

  return false;
}

function getNodeLabel(node) {
  if (node.id == window.MCMS_EDITOR.rootNode) {
    return "ROOT";
  }
  const component = componentRegister[node.component_id];

  return (
    node.values.content ??
    component?.metadata?.label ??
    component?.metadata?.name ??
    node.component_id
  );
}

function createTreeControls(nodeId, nodeIndex, childrenMax) {
  const controls = document.createElement("div");
  controls.className = "render-tree-node-controls";
  if (nodeId == window.MCMS_EDITOR.rootNode) {
    return controls;
  }

  const moveUp = document.createElement("button");
  moveUp.type = "button";
  moveUp.textContent = "↑";
  moveUp.title = "Move up";

  const moveDown = document.createElement("button");
  moveDown.type = "button";
  moveDown.textContent = "↓";
  moveDown.title = "Move down";
  if (nodeIndex == childrenMax - 1 || childrenMax <= 1) {
    moveDown.disabled = true;
    moveDown.classList.add("disabled");
  } else {
    moveDown.disabled = false;
    moveDown.classList.remove("disabled");
  }

  const remove = document.createElement("button");
  remove.type = "button";
  remove.textContent = "×";
  remove.title = "Delete";

  moveUp.addEventListener("click", (event) => {
    event.stopPropagation();
    if (nodeIndex == 0) {
      return;
    }
    moveNodeUp(nodeId);
  });

  moveDown.addEventListener("click", (event) => {
    event.stopPropagation();
    if (nodeIndex == childrenMax - 1 || childrenMax <= 1) {
      return;
    }
    moveNodeDown(nodeId);
  });

  remove.addEventListener("click", (event) => {
    event.stopPropagation();
    deleteNode(nodeId);
  });

  controls.append(moveUp, moveDown, remove);

  return controls;
}

function activateTab(tabName) {
  activeTab = tabName;

  document.querySelectorAll(".editor-tab").forEach((tab) => {
    tab.classList.toggle("is-active", tab.dataset.tab == tabName);
  });

  document.querySelectorAll(".editor-tab-panel").forEach((panel) => {
    panel.hidden = panel.dataset.tabPanel !== tabName;
  });
}

function updateTreeSelection() {
  document.querySelectorAll(".render-tree-node").forEach((item) => {
    item.classList.toggle(
      "is-selected",
      item.dataset.nodeId === selectedNode?.id,
    );
  });
}

function moveNodeUp(nodeId) {
  const parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  if (!parentId) {
    return;
  }

  const siblings = window.MCMS_EDITOR.childrenMapping[parentId] ?? [];
  const index = siblings.indexOf(nodeId);
  if (index <= 0) {
    return;
  }

  performTreeOperation({
    operation: "reorder",
    nodeId,
    index: index - 1,
  });
}

function moveNodeDown(nodeId) {
  const parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  if (!parentId) {
    return;
  }

  const siblings = window.MCMS_EDITOR.childrenMapping[parentId] ?? [];
  const index = siblings.indexOf(nodeId);

  if (index === -1 || index >= siblings.length - 1) {
    return;
  }

  performTreeOperation({
    operation: "reorder",
    nodeId,
    index: index + 1,
  });
}

function deleteNode(nodeId) {
  const parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  if (!parentId) {
    return;
  }

  performTreeOperation({
    operation: "remove",
    nodeId,
  });
  selectNode(null, window.MCMS_EDITOR.rootNode);
}

function addNode(nodeId, componentId) {
  performTreeOperation({
    operation: "add_child",
    parentId: nodeId,
    componentId,
  });
}

function addTemplate(nodeId, template) {
  performTreeOperation({
    operation: "add_template",
    parentId: nodeId,
    template,
  });
}

function updateNode(
  nodeId,
  nodeValues,
  dataContext,
  style = null,
  immediate = false,
) {
  scheduleNodeUpdate(
    nodeId,
    nodeValues,
    dataContext,
    style,
    immediate ? 0 : 2000,
  );
}

function updateEditorState(data) {
  new_nodes = data.nodes;
  new_childrenMapping = data.children_mapping;
  new_parentMapping = data.parent_mapping;

  window.MCMS_EDITOR.nodes = new_nodes;
  window.MCMS_EDITOR.childrenMapping = new_childrenMapping;
  window.MCMS_EDITOR.parentMapping = new_parentMapping;
  window.MCMS_EDITOR.rootNode = data.root_node;
  window.MCMS_EDITOR.published = data.published;
  window.MCMS_EDITOR.selectedNode = data.selected_layout;

  renderTree();
  renderCanvas(data.html);

  if (selectedNode && selectedNode.id && new_nodes[selectedNode.id]) {
    selectedNode = new_nodes[selectedNode.id];

    const element = getCanvasNode(selectedNode.id);

    if (element) {
      selectNode(element, selectedNode.id);
    }
  }
}

async function performTreeOperation(operation) {
  operation["layout"] = window.MCMS_EDITOR.selectedLayout;
  try {
    const response = await fetch(
      `${window.MCMS_EDITOR.treeOperationUrl}${pageId}/`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify(operation),
      },
    );

    const data = await response.json();

    if (data.events) {
      window.MCMSEventConsole?.addEvents(data.events);
    }

    if (!response.ok) {
      throw new Error(data.error || "Tree operation failed.");
    }

    updateEditorState(data);

    return data;
  } catch (error) {
    console.error("Tree operation failed:", error);
  }
}

function scheduleNodeUpdate(
  nodeId,
  nodeValues,
  dataContext,
  style,
  wait_time = 2000,
) {
  if (updateTimers.has(nodeId)) {
    clearTimeout(updateTimers.get(nodeId));
  }

  const timer = setTimeout(() => {
    updateTimers.delete(nodeId);

    performTreeOperation({
      operation: "update_node",
      nodeId,
      nodeValues,
      dataContext,
      style,
    });
  }, wait_time);

  updateTimers.set(nodeId, timer);
}

function focusCanvasNode(nodeId) {
  const element = getCanvasNode(nodeId);

  const iframe = document.querySelector(".canvas-page");

  if (!element || !iframe) {
    return;
  }

  const rect = element.getBoundingClientRect();
  const iframeRect = iframe.getBoundingClientRect();
  const isVisible =
    rect.top >= iframeRect.top && rect.bottom <= iframeRect.bottom;

  if (!isVisible) {
    element.scrollIntoView({
      behavior: "smooth",
      block: "center",
      inline: "center",
    });
  }
}

function focusTreeNode(nodeId) {
  let parentId = window.MCMS_EDITOR.parentMapping[nodeId];

  while (parentId) {
    expandTreeNode(parentId);
    parentId = window.MCMS_EDITOR.parentMapping[parentId];
  }

  const element = document.querySelector(
    `.render-tree-node-row[data-node-id="${nodeId}"]`,
  );

  const panel = document.querySelector(".editor-tree-panel");

  if (!element || !panel) {
    return;
  }

  const elementRect = element.getBoundingClientRect();
  const panelRect = panel.getBoundingClientRect();

  const isVisible =
    elementRect.top >= panelRect.top && elementRect.bottom <= panelRect.bottom;

  if (!isVisible) {
    element.scrollIntoView({
      behavior: "smooth",
      block: "center",
    });
  }
}

function expandTreeNode(nodeId) {
  const row = document.querySelector(
    `.render-tree-node-row[data-node-id="${nodeId}"]`,
  );

  if (!row) {
    return;
  }

  const wrapper = row.parentElement;

  if (!wrapper) {
    return;
  }

  const childrenContainer = wrapper.querySelector(
    ":scope > .render-tree-children",
  );

  if (!childrenContainer) {
    return;
  }

  const toggle = row.querySelector(".render-tree-toggle");

  childrenContainer.hidden = false;

  if (toggle) {
    toggle.textContent = "▾";
  }
}

function renderDataContextEditor(panel, node) {
  const section = document.createElement("div");
  section.className = "property-section data-context-editor";

  const heading = document.createElement("h3");
  heading.textContent = "Data Context";

  section.appendChild(heading);

  const dataContext = node.data_context;

  // Type
  const typeField = document.createElement("div");
  typeField.className = "property-field";

  const typeLabel = document.createElement("label");
  typeLabel.textContent = "Type";

  const typeInput = document.createElement("select");

  const dataContextDiv = document.createElement("div");
  dataContextDiv.className = "data-context-data-field";

  if (!dataContext) {
    dataContextDiv.classList.add("inactive");
  }

  dataContextTypes.forEach(([value, label]) => {
    const option = document.createElement("option");

    option.value = value;
    option.textContent = label;
    if (dataContext) {
      option.selected = dataContext.type === value;
    } else {
      option.selected = value === "None";
    }

    typeInput.appendChild(option);
  });

  typeInput.addEventListener("change", () => {
    let currDataContext = node.data_context;

    if (typeInput.value === "None") {
      node.data_context = null;
      dataContextDiv.classList.add("inactive");
      return updateDataContext(node, (immediate = true));
    } else {
      dataContextDiv.classList.remove("inactive");
    }

    if (currDataContext !== null) {
      node.data_context = {
        type: typeInput.value,
        source: currDataContext.source,
        context: currDataContext.context,
        query: currDataContext.query,
      };
    } else {
      node.data_context = {
        type: typeInput.value,
        source: "",
        context: "",
        query: {},
      };
      return updateDataContext(node, (immediate = true));
    }

    updateDataContext(node);
  });

  typeField.appendChild(typeLabel);
  typeField.appendChild(typeInput);
  section.appendChild(typeField);

  // Source
  const sourceField = document.createElement("div");
  sourceField.className = "property-field";

  const sourceLabel = document.createElement("label");
  sourceLabel.textContent = "Source";

  const sourceInput = document.createElement("input");
  sourceInput.type = "text";
  sourceInput.value = dataContext?.source ?? "";
  sourceInput.setAttribute("list", "mcms-data-sources");

  sourceInput.addEventListener("input", () => {
    dataContext.source = sourceInput.value;
    updateDataContext(node);
  });

  sourceField.appendChild(sourceLabel);
  sourceField.appendChild(sourceInput);
  dataContextDiv.appendChild(sourceField);

  // Context
  const contextField = document.createElement("div");
  contextField.className = "property-field";

  const contextLabel = document.createElement("label");
  contextLabel.textContent = "Context";

  const contextInput = document.createElement("input");
  contextInput.type = "text";
  contextInput.value = dataContext?.context ?? "";

  contextInput.addEventListener("input", () => {
    dataContext.context = contextInput.value;
    updateDataContext(node);
  });

  contextField.appendChild(contextLabel);
  contextField.appendChild(contextInput);
  dataContextDiv.appendChild(contextField);

  // Query
  let pagination = dataContext?.query?.pagination;
  const queryField = document.createElement("fieldset");

  if (pagination) {
    delete dataContext?.query["pagination"];
  }

  const queryEditor = new ObjectEditor(queryField, "Query", {
    value: dataContext?.query ?? {},
    onChange: (updatedValue, immediate = false) => {
      try {
        dataContext.query = JSON.parse(updatedValue);

        if (pagination) {
          dataContext.query["pagination"] = pagination;
        }

        queryInput.classList.remove("is-invalid");
        updateDataContext(node, immediate);
      } catch {
        queryInput.classList.add("is-invalid");
      }
    },
    onError: (error) => {
      console.error("Failed to update Query properties.", error);
    },
  });
  dataContextDiv.appendChild(queryField);

  // Pagination
  const paginationField = document.createElement("div");
  paginationField.className = "property-field";

  const paginationLabel = document.createElement("label");
  paginationLabel.textContent = "Pagination";

  const paginationInput = document.createElement("input");
  paginationInput.type = "checkbox";
  paginationInput.checked = pagination;

  paginationInput.addEventListener("change", (e) => {
    if (!e.target.checked) {
      delete dataContext.query.pagination;
      updateDataContext(node, (immediate = true));
      return;
    }

    dataContext.query.pagination = {
      key: "page",
      per_page: 10,
    };
    updateDataContext(node, (immediate = true));
  });

  paginationField.appendChild(paginationLabel);
  paginationField.appendChild(paginationInput);
  dataContextDiv.appendChild(paginationField);

  if (paginationInput.checked) {
    let key = pagination?.key ?? "";
    let per_page = pagination?.per_page ?? 10;

    const paginationKeyField = document.createElement("div");
    paginationKeyField.className = "property-field";
    const paginationKeyLabel = document.createElement("label");
    paginationKeyLabel.textContent = "Key";

    const paginationKeyInput = document.createElement("input");
    paginationKeyInput.type = "text";
    paginationKeyInput.value = key;

    paginationKeyInput.addEventListener("input", () => {
      pagination.key = paginationKeyInput.value;
      dataContext.query = pagination;
      updateDataContext(node);
    });

    paginationKeyField.appendChild(paginationKeyLabel);
    paginationKeyField.appendChild(paginationKeyInput);
    dataContextDiv.appendChild(paginationKeyField);

    const paginationPerPageField = document.createElement("div");
    paginationPerPageField.className = "property-field";
    const paginationPerPageLabel = document.createElement("label");
    paginationPerPageLabel.textContent = "Per Page";

    const paginationPerPageInput = document.createElement("input");
    paginationPerPageInput.type = "number";
    paginationPerPageInput.value = per_page;

    paginationPerPageInput.addEventListener("input", () => {
      pagination.per_page = parseInt(paginationPerPageInput.value, 10);
      dataContext.query = pagination;
      updateDataContext(node);
    });

    paginationPerPageField.appendChild(paginationPerPageLabel);
    paginationPerPageField.appendChild(paginationPerPageInput);
    dataContextDiv.appendChild(paginationPerPageField);
  }

  section.appendChild(dataContextDiv);

  panel.appendChild(section);

  renderDataSourceSuggestions();
}

function renderDataSourceSuggestions() {
  let datalist = document.getElementById("mcms-data-sources");

  if (!datalist) {
    datalist = document.createElement("datalist");
    datalist.id = "mcms-data-sources";
    document.body.appendChild(datalist);
  }

  datalist.innerHTML = "";

  Object.keys(window.MCMS_EDITOR.dataMapping).forEach((source) => {
    const option = document.createElement("option");
    option.value = source;

    datalist.appendChild(option);
  });
}

function updateDataContext(node, immediate = false) {
  if (immediate) {
    performTreeOperation({
      operation: "update_node",
      nodeId: node.id,
      nodeValues: node.values,
      dataContext: node.data_context,
      style: node.style ?? null,
    });
  } else {
    scheduleNodeUpdate(
      (nodeId = node.id),
      (nodeValues = node.values),
      (dataContext = node.data_context),
      (style = node.style),
      (wait_time = 1000),
    );
  }
}
