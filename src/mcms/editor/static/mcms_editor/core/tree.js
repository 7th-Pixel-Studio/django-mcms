// @ts-check
/**
 * Render tree helpers without the DOM, shared by the page and layout editor
 * (and tested with ``node --test``).
 *
 * @module
 */

/**
 * @typedef {{id: string, component_id: string, values: Record<string, any>}} EditorNode
 * @typedef {{html_tag?: Record<string, Record<string, string>> | null,
 *            metadata?: {label?: string, name?: string}}} EditorComponent
 */

/**
 * Return the node with ``nodeId``, or ``null``.
 *
 * @param {Record<string, EditorNode> | null | undefined} nodes
 * @param {string | null | undefined} nodeId
 * @returns {EditorNode | null}
 */
export function findNode(nodes, nodeId) {
  if (!nodes || !nodeId) {
    return null;
  }
  return nodes[nodeId] ?? null;
}

/**
 * Whether ``targetId`` is a descendant of ``ancestorId``.
 *
 * @param {Record<string, string[]>} childrenMapping parent id → child ids
 * @param {string} ancestorId
 * @param {string} targetId
 * @returns {boolean}
 */
export function isDescendant(childrenMapping, ancestorId, targetId) {
  for (const childId of childrenMapping[ancestorId] ?? []) {
    if (
      childId === targetId ||
      isDescendant(childrenMapping, childId, targetId)
    ) {
      return true;
    }
  }
  return false;
}

/**
 * The label shown for a node in the tree: its text, or its component's name.
 *
 * @param {EditorNode} node
 * @param {EditorComponent | undefined} component
 * @param {boolean} isRoot
 * @returns {string}
 */
export function nodeLabel(node, component, isRoot) {
  if (isRoot) {
    return "ROOT";
  }
  return (
    node.values.content ??
    component?.metadata?.label ??
    component?.metadata?.name ??
    node.component_id
  );
}

/**
 * The HTML tag a node renders with when a field chooses it (e.g. a heading's
 * ``level``), or ``null`` when the component has a fixed tag.
 *
 * @param {EditorNode} node
 * @param {EditorComponent | undefined} component
 * @returns {string | null}
 */
export function resolveHtmlTag(node, component) {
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

/**
 * A node of a tree in its stored form (the server's ``tree`` key), with its
 * children nested.
 *
 * @typedef {{id: string, component_id: string, children: StoredNode[],
 *            [key: string]: any}} StoredNode
 * @typedef {{version: number, tree: StoredNode}} StoredTree
 */

/**
 * Return a copy of the branch rooted at ``nodeId`` as a tree of its own (the
 * form the ``paste`` operation takes), or ``null`` if there is no such node.
 *
 * @param {StoredTree | null | undefined} stored
 * @param {string} nodeId
 * @returns {StoredTree | null}
 */
export function extractSubtree(stored, nodeId) {
  if (!stored || !stored.tree) {
    return null;
  }
  /** @type {StoredNode[]} */
  const pending = [stored.tree];
  while (pending.length > 0) {
    const node = /** @type {StoredNode} */ (pending.pop());
    if (node.id === nodeId) {
      return { version: stored.version, tree: structuredClone(node) };
    }
    pending.push(...(node.children ?? []));
  }
  return null;
}

/**
 * Where a pasted branch goes, next to the selected node.
 *
 * It goes right after the selection, under the same parent; with the root
 * (or nothing) selected, it goes at the end of the root.
 *
 * @param {Record<string, string[]>} childrenMapping
 * @param {Record<string, string | null>} parentMapping
 * @param {string} rootId
 * @param {string | null | undefined} selectedId
 * @returns {{parentId: string, index: number}}
 */
export function pastePosition(
  childrenMapping,
  parentMapping,
  rootId,
  selectedId,
) {
  const parentId = selectedId ? parentMapping[selectedId] : null;
  if (!selectedId || !parentId || selectedId === rootId) {
    return { parentId: rootId, index: (childrenMapping[rootId] ?? []).length };
  }
  const siblings = childrenMapping[parentId] ?? [];
  return { parentId, index: siblings.indexOf(selectedId) + 1 };
}

/**
 * The ids from the root down to ``nodeId`` (both included), or ``[]`` for an
 * unknown node.
 *
 * @param {Record<string, string | null>} parentMapping
 * @param {string | null | undefined} nodeId
 * @returns {string[]}
 */
export function ancestorPath(parentMapping, nodeId) {
  if (!nodeId || !(nodeId in parentMapping)) {
    return [];
  }
  /** @type {string[]} */
  const path = [];
  const seen = new Set();
  /** @type {string | null | undefined} */
  let current = nodeId;
  while (current && !seen.has(current)) {
    seen.add(current);
    path.unshift(current);
    current = parentMapping[current];
  }
  return path;
}

/** Matches a data expression such as ``--post.title--`` or ``--!item--``. */
export const EXPRESSION_PATTERN = /--!?[A-Za-z_][\w.]*--/;

/**
 * @typedef {{type?: string, source?: string, context?: string,
 *            query?: Record<string, any> | null}} EditorDataContext
 * @typedef {EditorNode & {data_context?: EditorDataContext | null}} ContextNode
 */

/**
 * Whether a node's text can be edited on the canvas.
 *
 * It can when its component has a text ``content_field``, the value is plain
 * text (no data expression), and neither the node nor an ancestor has a data
 * context (those nodes are drawn once per item, so the canvas text is not
 * the value).
 *
 * @param {ContextNode} node
 * @param {{content_field?: string | null,
 *          fields?: Record<string, {type?: string}>} | undefined} component
 * @param {Record<string, ContextNode>} nodes
 * @param {Record<string, string | null>} parentMapping
 * @returns {string | null} The field to edit, or ``null``.
 */
export function inlineTextField(node, component, nodes, parentMapping) {
  const field = component?.content_field;
  if (!field) {
    return null;
  }
  const type = component?.fields?.[field]?.type;
  if (type !== "text" && type !== "long_text") {
    return null;
  }
  const value = node.values?.[field];
  if (value !== undefined && value !== null && typeof value !== "string") {
    return null;
  }
  if (typeof value === "string" && EXPRESSION_PATTERN.test(value)) {
    return null;
  }
  for (const id of ancestorPath(parentMapping, node.id)) {
    if (nodes[id]?.data_context) {
      return null;
    }
  }
  return field;
}

/**
 * A data expression the editor offers, grouped by the data it reads.
 *
 * @typedef {{group: string, expression: string, label: string}} DataChoice
 */

/**
 * The data expressions a node's values can use: for each data context on the
 * node or an ancestor (nearest first), its name and, for database sources,
 * its allowed fields.
 *
 * @param {string} nodeId
 * @param {Record<string, ContextNode>} nodes
 * @param {Record<string, string | null>} parentMapping
 * @param {Record<string, Record<string, {type?: string}>>} dataMapping
 *   Allowed fields of each database source (``data_mapping``).
 * @returns {DataChoice[]}
 */
export function dataChoices(nodeId, nodes, parentMapping, dataMapping) {
  /** @type {DataChoice[]} */
  const choices = [];
  const names = new Set();
  for (const id of ancestorPath(parentMapping, nodeId).reverse()) {
    const context = nodes[id]?.data_context;
    const name = context?.context?.trim();
    if (!context || !name || names.has(name) || !/^[A-Za-z_]\w*$/.test(name)) {
      continue;
    }
    names.add(name);
    const group = `${name} (${context.type ?? "data"}${context.source ? `: ${context.source}` : ""})`;
    const add = (/** @type {string} */ path, /** @type {string} */ label) =>
      choices.push({ group, expression: `--${path}--`, label });

    const fields =
      context.type === "Internal" ? dataMapping?.[context.source ?? ""] : null;
    if (context.query?.pagination) {
      add(`${name}.items`, "items (the records of this page)");
      for (const key of ["page", "pages", "total", "per_page"]) {
        add(`${name}.pagination.${key}`, `pagination.${key}`);
      }
    } else if (fields) {
      for (const field of [
        "pk",
        ...Object.keys(fields).filter((f) => f !== "pk"),
      ]) {
        add(`${name}.${field}`, field);
      }
    } else {
      add(name, name);
    }
  }
  return choices;
}

/**
 * Insert ``text`` into ``value`` in place of the selection ``start``–``end``.
 *
 * @param {string} value
 * @param {string} text
 * @param {number | null} start
 * @param {number | null} end
 * @returns {{value: string, caret: number}}
 */
export function insertAt(value, text, start, end) {
  const from = Math.min(Math.max(start ?? value.length, 0), value.length);
  const to = Math.min(Math.max(end ?? from, from), value.length);
  return {
    value: value.slice(0, from) + text + value.slice(to),
    caret: from + text.length,
  };
}
