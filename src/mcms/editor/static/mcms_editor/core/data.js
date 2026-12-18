// @ts-check
/**
 * What data an element can read: the data contexts of the element and its
 * ancestors, their fields, pagination keys and the page's URL parameters.
 *
 * Pure functions (no DOM), shared by the Insert data menu, the data context
 * editor's source list and the pagination key picker, and tested in Node.
 *
 * @module
 */

import { ancestorPath } from "./tree.js";

/** The fields of a site search result (``mcms.pages.search``). */
export const SEARCH_FIELDS = ["title", "path", "description", "excerpt"];

/** The values of a paginated context's ``pagination``. */
export const PAGINATION_FIELDS = ["page", "pages", "total", "per_page"];

/** A context name that expressions can use (``--name.field--``). */
const NAME = /^[A-Za-z_]\w*$/;

/** A whole-value expression: ``--name.path.to.value--``. */
const EXPRESSION = /^--([A-Za-z_]\w*)((?:\.[A-Za-z_]\w*)*)--$/;

/**
 * @typedef {object} DataContextValue
 * @property {string} [type] ``Internal``, ``Context``, ``Json``, ``Search``.
 * @property {string} [source]
 * @property {string} [context]
 * @property {Record<string, any>} [query]
 */

/**
 * @typedef {{data_context?: DataContextValue | null}} ContextNode
 */

/**
 * Fields of each database source, as the server describes them.
 *
 * @typedef {Record<string, Record<string, {type?: string, lookup?: boolean}>>} DataMapping
 */

/**
 * What a data context gives its subtree.
 *
 * @typedef {object} ContextInfo
 * @property {string} name The context's name (``post``).
 * @property {string} nodeId The node that has the data context.
 * @property {string} type
 * @property {string} source
 * @property {boolean} paginated Holds ``items`` and ``pagination``.
 * @property {string | null} paginationKey Its pagination key (``?<key>_page=``).
 * @property {string[] | null} recordFields Fields of each record, if known.
 */

/**
 * Return a database source's fields, ``pk`` first.
 *
 * @param {DataMapping} dataMapping
 * @param {string} source
 * @returns {string[] | null}
 */
export function sourceFields(dataMapping, source) {
  const fields = dataMapping?.[source];
  if (!fields) {
    return null;
  }
  return ["pk", ...Object.keys(fields).filter((name) => name !== "pk")];
}

/**
 * Return the fields a database source can be looked up by, ``pk`` first.
 *
 * @param {DataMapping} dataMapping
 * @param {string} source
 * @returns {string[]}
 */
export function lookupFields(dataMapping, source) {
  const fields = dataMapping?.[source] ?? {};
  return [
    "pk",
    ...Object.entries(fields)
      .filter(([name, info]) => name !== "pk" && info?.lookup)
      .map(([name]) => name),
  ];
}

/**
 * Describe one data context, given the contexts above it.
 *
 * A ``Context`` source such as ``--dests.items--`` reads records an ancestor
 * loaded, so its records have that ancestor's fields.
 *
 * @param {string} nodeId
 * @param {DataContextValue} context
 * @param {Map<string, ContextInfo>} above Contexts of the ancestors, by name.
 * @param {DataMapping} dataMapping
 * @returns {ContextInfo}
 */
function describeContext(nodeId, context, above, dataMapping) {
  const name = String(context.context ?? "").trim();
  const type = String(context.type ?? "");
  const source = String(context.source ?? "").trim();
  const pagination = context.query?.pagination;

  /** @type {string[] | null} */
  let recordFields = null;
  if (type === "Internal") {
    recordFields = sourceFields(dataMapping, source);
  } else if (type === "Search") {
    recordFields = SEARCH_FIELDS;
  } else if (type === "Context") {
    const match = EXPRESSION.exec(source);
    const base = match ? above.get(match[1]) : undefined;
    const rest = match?.[2] ?? "";
    if (base && ((base.paginated && rest === ".items") || rest === "")) {
      recordFields = base.recordFields;
    }
  }

  return {
    name,
    nodeId,
    type,
    source,
    paginated: Boolean(pagination),
    paginationKey: pagination ? String(pagination.key || name) : null,
    recordFields,
  };
}

/**
 * Return the data contexts a node can read, nearest first.
 *
 * @param {string} nodeId
 * @param {Record<string, ContextNode>} nodes
 * @param {Record<string, string | null>} parentMapping
 * @param {DataMapping} dataMapping
 * @param {{includeSelf?: boolean}} [options] ``includeSelf: false`` leaves
 *   out the node's own context (for choosing the node's own source).
 * @returns {ContextInfo[]}
 */
export function describeContexts(
  nodeId,
  nodes,
  parentMapping,
  dataMapping,
  { includeSelf = true } = {},
) {
  const path = ancestorPath(parentMapping, nodeId);
  if (!includeSelf) {
    path.pop();
  }
  /** @type {Map<string, ContextInfo>} */
  const known = new Map();
  for (const id of path) {
    const context = nodes[id]?.data_context;
    const name = String(context?.context ?? "").trim();
    if (!context || !NAME.test(name)) {
      continue;
    }
    // A nearer context with the same name hides the farther one.
    known.delete(name);
    known.set(name, describeContext(id, context, known, dataMapping));
  }
  return [...known.values()].reverse();
}

/**
 * The expressions offered for one context, ``[expression, label]``.
 *
 * @param {ContextInfo} info
 * @returns {[string, string][]}
 */
export function contextExpressions(info) {
  const { name } = info;
  if (info.paginated) {
    return [
      [`--${name}.items--`, "items (the records of this page)"],
      ...PAGINATION_FIELDS.map(
        (key) =>
          /** @type {[string, string]} */ ([
            `--${name}.pagination.${key}--`,
            `pagination.${key}`,
          ]),
      ),
    ];
  }
  if (info.recordFields) {
    return info.recordFields.map((field) => [`--${name}.${field}--`, field]);
  }
  return [[`--${name}--`, name]];
}

/**
 * A data expression the editor offers, grouped by the data it reads.
 *
 * @typedef {{group: string, expression: string, label: string}} DataChoice
 */

/**
 * The data expressions a node's values can use: for each data context on the
 * node or an ancestor (nearest first), its fields (also those reached
 * through a ``Context`` source, such as each record of ``--dests.items--``),
 * then the page's URL parameters.
 *
 * @param {string} nodeId
 * @param {Record<string, ContextNode>} nodes
 * @param {Record<string, string | null>} parentMapping
 * @param {DataMapping} dataMapping
 * @param {string | null} [pagePath] The page's path (``/dest/<title>/``).
 * @returns {DataChoice[]}
 */
export function dataChoices(
  nodeId,
  nodes,
  parentMapping,
  dataMapping,
  pagePath,
) {
  /** @type {DataChoice[]} */
  const choices = [];
  for (const info of describeContexts(
    nodeId,
    nodes,
    parentMapping,
    dataMapping,
  )) {
    const group = `${info.name} (${info.type || "data"}${info.source ? `: ${info.source}` : ""})`;
    for (const [expression, label] of contextExpressions(info)) {
      choices.push({ group, expression, label });
    }
  }
  for (const name of urlParameters(pagePath)) {
    choices.push({ group: "URL", expression: `--url.${name}--`, label: name });
  }
  return choices;
}

/**
 * The sources a ``Context`` data context can read: what its ancestors
 * loaded. ``[expression, label]`` pairs, nearest context first.
 *
 * @param {ContextInfo[]} contexts From :func:`describeContexts` without the
 *   node itself.
 * @returns {[string, string][]}
 */
export function contextSourceChoices(contexts) {
  /** @type {[string, string][]} */
  const choices = [];
  for (const info of contexts) {
    if (info.paginated) {
      choices.push([
        `--${info.name}.items--`,
        `${info.name} › items (this page)`,
      ]);
    } else {
      choices.push([`--${info.name}--`, info.name]);
    }
  }
  return choices;
}

/**
 * The pagination keys used on the page, ``[key, label]``: the node's own
 * contexts' keys first, then the rest of the page's.
 *
 * Navigation buttons name the key whose pages they turn (``data-key``).
 *
 * @param {string} nodeId
 * @param {Record<string, ContextNode>} nodes
 * @param {Record<string, string | null>} parentMapping
 * @returns {[string, string][]}
 */
export function paginationKeys(nodeId, nodes, parentMapping) {
  const near = new Set(ancestorPath(parentMapping, nodeId));
  /** @type {Map<string, string>} */
  const keys = new Map();
  const ids = Object.keys(nodes).sort(
    (a, b) => Number(near.has(b)) - Number(near.has(a)),
  );
  for (const id of ids) {
    const context = nodes[id]?.data_context;
    const pagination = context?.query?.pagination;
    if (!pagination) {
      continue;
    }
    const key = String(pagination.key || context?.context || "").trim();
    if (key && !keys.has(key)) {
      const from = String(context?.context ?? "");
      keys.set(key, from && from !== key ? `${key} (pages of ${from})` : key);
    }
  }
  return [...keys.entries()];
}

/**
 * The parameters of a page path (``/dest/<title>/`` → ``["title"]``).
 *
 * @param {string | null | undefined} path
 * @returns {string[]}
 */
export function urlParameters(path) {
  // ``<title>`` or, with a converter, ``<int:year>``.
  return [...String(path ?? "").matchAll(/<(?:\w+:)?([A-Za-z_]\w*)>/g)].map(
    (match) => match[1],
  );
}
