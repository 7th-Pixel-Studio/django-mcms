let selectedNode = null;
let selectedNodeType = null;

const nodes = JSON.parse(
  document.getElementById("mcms-editor-nodes").textContent,
);
const component_register = JSON.parse(
  document.getElementById("mcms-editor-components").textContent,
);

window.MCMS_EDITOR = {
  nodes: nodes,
  component_register: component_register,
};

document.addEventListener("DOMContentLoaded", () => {
  const canvas = document.querySelector(".editor-canvas");

  if (!canvas) {
    return;
  }

  canvas.addEventListener("click", (event) => {
    const element = event.target.closest(".editor-canvas [id]");

    if (!element || !canvas.contains(element)) {
      return;
    }

    event.preventDefault();
    event.stopPropagation();

    const nodeId = element.id;

    selectNode(element, nodeId);
  });
});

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
  document.querySelectorAll(".mcms-editor-selected").forEach((node) => {
    node.classList.remove("mcms-editor-selected");
  });

  element.classList.add("mcms-editor-selected");

  const node = findNode(window.MCMS_EDITOR.nodes, nodeId);
  if (!node) {
    console.warn("RenderNode not found:", nodeId);
    return;
  }

  selectedNode = node;
  selectedNodeType = element.classList[0];

  displayNodeProperties(node);
}

function displayNodeProperties(node) {
  const panel = document.querySelector(".properties-panel");

  if (!panel) {
    return;
  }

  panel.innerHTML = "";

  const component = document.createElement("div");
  component.textContent = node.component_id;

  panel.appendChild(component);

  Object.entries(node.values).forEach(([name, value]) => {
    const field = document.createElement("div");

    const label = document.createElement("label");
    label.textContent = name;

    value_field =
      window.MCMS_EDITOR.component_register[selectedNodeType].fields[name];

    if (value_field == "text") {
      const input = document.createElement("input");
      input.type = "text";
      input.value = value ?? "";
      input.addEventListener("input", () => {
        selectedNode.values[name] = input.value;

        updateCanvasNode(selectedNode);
      });

      field.appendChild(label);
      field.appendChild(input);

      panel.appendChild(field);
    }
  });
}

function updateCanvasNode(node) {
  const element = document.getElementById(node.id);
  console.log("Updating canvas node:", node.id, element);
  console.log("Component Registre: ", window.MCMS_EDITOR.component_register);

  if (!element) {
    return;
  }

  if (node.values.content !== undefined) {
    element.textContent = node.values.content;
  }
}
