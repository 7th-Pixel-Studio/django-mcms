let selectedNode = null;
let selectedNodeType = null;
let activeTab = "properties";

const pageId = JSON.parse(document.getElementById("mcms-page-id").textContent);

const nodes = JSON.parse(
  document.getElementById("mcms-editor-nodes").textContent,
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

const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

window.MCMS_EDITOR = {
  nodes: nodes,
  componentRegister: componentRegister,
  childrenMapping: childrenMapping,
  parentMapping: parentMapping,
  rootNode: rootNode,
  treeOperationUrl: treeOperationUrl,
};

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
    button.classList.toggle("active", button.dataset.viewport === viewport);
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

  element.classList.add("mcms-editor-selected");

  const node = findNode(window.MCMS_EDITOR.nodes, nodeId);

  if (!node) {
    console.warn("RenderNode not found:", nodeId);
    return;
  }

  selectedNode = node;
  selectedNodeType = node.component_id;

  activateTab("properties");
  displayNodeProperties(node);

  updateTreeSelection();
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
  title.textContent = node.component_id;

  panel.appendChild(title);

  Object.entries(component.fields).forEach(([name, params]) => {
    const type = params.type;
    const field = document.createElement("div");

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
    field.appendChild(input);

    panel.appendChild(field);
  });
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
      option.selected = String(value) === String(optionValue);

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

function updateCanvasNode(node, fieldName) {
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
    updateNode(node.id, node.values);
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
  updateNode(node.id, node.values);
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

  Object.entries(window.MCMS_EDITOR.componentRegister).forEach(
    ([identifier, component]) => {
      const item = document.createElement("button");

      item.type = "button";
      item.className = "component-item";
      item.dataset.componentId = identifier;

      item.addEventListener("click", (event) => {
        const element = event.target.closest("button");
        if (!element) {
          return;
        }
        addNode(selectedNode.id, element.dataset.componentId);
      });

      const name = document.createElement("span");
      name.className = "component-item-name";
      name.textContent =
        component.metadata?.label ?? component.metadata?.name ?? identifier;

      item.appendChild(name);

      panel.appendChild(item);
    },
  );
}

function selectNodeById(nodeId) {
  const node = window.MCMS_EDITOR.nodes[nodeId];

  if (!node) {
    return;
  }

  const element = getCanvasNode(nodeId);

  if (!element) {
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
}

function addNode(nodeId, componentId) {
  performTreeOperation({
    operation: "add_child",
    parentId: nodeId,
    componentId,
  });
}

function updateNode(nodeId, nodeValues) {
  // TODO: Change updateNode to buffer changes for a specific amount of time before committing to the database
  // This should use a queued update system that can be called when the components are being updated / added as well
  performTreeOperation({
    operation: "update_node",
    nodeId,
    nodeValues,
  });
}

function updateEditorState(data) {
  new_nodes = data.nodes;
  new_childrenMapping = data.children_mapping;
  new_parentMapping = data.parent_mapping;

  window.MCMS_EDITOR.nodes = new_nodes;
  window.MCMS_EDITOR.childrenMapping = new_childrenMapping;
  window.MCMS_EDITOR.parentMapping = new_parentMapping;
  window.MCMS_EDITOR.rootNode = data.root_node;

  renderTree();
  renderCanvas(data.html);

  if (selectedNode.id && new_nodes[selectedNode.id]) {
    selectedNode = new_nodes[selectedNode.id];

    const element = getCanvasNode();

    if (element) {
      selectNode(element, selectedNode.id);
    }
  }
}

async function performTreeOperation(operation) {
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

    if (!response.ok) {
      throw new Error(data.error || "Tree operation failed.");
    }

    updateEditorState(data);
  } catch (error) {
    console.error("Tree operation failed:", error);
  }
}
