// Tests of the editor's DOM-free tree helpers (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  ancestorPath,
  dataChoices,
  extractSubtree,
  findNode,
  inlineTextField,
  insertAt,
  isDescendant,
  nodeLabel,
  pastePosition,
  resolveHtmlTag,
} from "../../../src/mcms/editor/static/mcms_editor/core/tree.js";

const children = { root: ["a", "b"], a: ["a1"], a1: ["a1x"], b: [] };

test("findNode returns the node or null", () => {
  const nodes = { a: { id: "a", component_id: "text", values: {} } };
  assert.equal(findNode(nodes, "a"), nodes.a);
  assert.equal(findNode(nodes, "missing"), null);
  assert.equal(findNode(null, "a"), null);
  assert.equal(findNode(nodes, null), null);
});

test("isDescendant follows the children mapping", () => {
  assert.equal(isDescendant(children, "root", "a1x"), true);
  assert.equal(isDescendant(children, "a", "a1x"), true);
  assert.equal(isDescendant(children, "a", "b"), false);
  assert.equal(isDescendant(children, "b", "a"), false);
  assert.equal(isDescendant(children, "unknown", "a"), false);
});

test("nodeLabel prefers the text, then the component's name", () => {
  const node = {
    id: "n",
    component_id: "paragraph",
    values: { content: "Hello" },
  };
  assert.equal(nodeLabel(node, undefined, false), "Hello");
  assert.equal(
    nodeLabel(
      { ...node, values: {} },
      { metadata: { label: "Paragraph" } },
      false,
    ),
    "Paragraph",
  );
  assert.equal(
    nodeLabel({ ...node, values: {} }, undefined, false),
    "paragraph",
  );
  assert.equal(nodeLabel(node, undefined, true), "ROOT");
});

test("resolveHtmlTag picks the tag chosen by a field", () => {
  const heading = { html_tag: { level: { 1: "h1", 2: "h2" } } };
  assert.equal(
    resolveHtmlTag(
      { id: "h", component_id: "heading", values: { level: 2 } },
      heading,
    ),
    "h2",
  );
  assert.equal(
    resolveHtmlTag({ id: "h", component_id: "heading", values: {} }, heading),
    null,
  );
  assert.equal(
    resolveHtmlTag({ id: "p", component_id: "p", values: {} }, {}),
    null,
  );
  assert.equal(
    resolveHtmlTag({ id: "p", component_id: "p", values: {} }, undefined),
    null,
  );
});

const stored = {
  version: 1,
  tree: {
    id: "root",
    component_id: "container",
    children: [
      {
        id: "a",
        component_id: "container",
        children: [{ id: "a1", component_id: "text", children: [] }],
      },
      { id: "b", component_id: "text", children: [] },
    ],
  },
};

test("extractSubtree copies a branch as a tree of its own", () => {
  const branch = extractSubtree(stored, "a");
  assert.deepEqual(branch, { version: 1, tree: stored.tree.children[0] });
  branch.tree.children.push({ id: "x", component_id: "text", children: [] });
  assert.equal(stored.tree.children[0].children.length, 1);
});

test("extractSubtree finds deep nodes and returns null for unknown ones", () => {
  assert.equal(extractSubtree(stored, "a1").tree.id, "a1");
  assert.equal(extractSubtree(stored, "nope"), null);
  assert.equal(extractSubtree(null, "a"), null);
});

test("pastePosition puts the branch after the selection", () => {
  const parents = { root: null, a: "root", b: "root", a1: "a" };
  assert.deepEqual(pastePosition(children, parents, "root", "a"), {
    parentId: "root",
    index: 1,
  });
  assert.deepEqual(pastePosition(children, parents, "root", "a1"), {
    parentId: "a",
    index: 1,
  });
});

test("pastePosition uses the end of the root without a selection", () => {
  const parents = { root: null, a: "root", b: "root" };
  for (const selected of [null, undefined, "root", "unknown"]) {
    assert.deepEqual(pastePosition(children, parents, "root", selected), {
      parentId: "root",
      index: 2,
    });
  }
});

const parentsOf = {
  root: null,
  list: "root",
  card: "list",
  title: "card",
  other: "root",
};

test("ancestorPath goes from the root to the node", () => {
  assert.deepEqual(ancestorPath(parentsOf, "title"), [
    "root",
    "list",
    "card",
    "title",
  ]);
  assert.deepEqual(ancestorPath(parentsOf, "root"), ["root"]);
  assert.deepEqual(ancestorPath(parentsOf, "nope"), []);
  assert.deepEqual(ancestorPath(parentsOf, null), []);
});

test("ancestorPath stops at a loop", () => {
  assert.deepEqual(ancestorPath({ a: "b", b: "a" }, "a"), ["b", "a"]);
});

const textComponent = {
  content_field: "content",
  fields: { content: { type: "text" }, level: { type: "choice" } },
};

function contextNodes(context) {
  return {
    root: { id: "root", component_id: "container", values: {} },
    list: {
      id: "list",
      component_id: "container",
      values: {},
      data_context: context,
    },
    card: { id: "card", component_id: "container", values: {} },
    title: { id: "title", component_id: "heading", values: { content: "Hi" } },
    other: {
      id: "other",
      component_id: "heading",
      values: { content: "Plain" },
    },
  };
}

test("inlineTextField allows plain text outside data contexts", () => {
  const nodes = contextNodes({
    type: "Internal",
    source: "posts",
    context: "post",
  });
  assert.equal(
    inlineTextField(nodes.other, textComponent, nodes, parentsOf),
    "content",
  );
  assert.equal(
    inlineTextField(nodes.title, textComponent, nodes, parentsOf),
    null,
  );
});

test("inlineTextField refuses expressions, other types and components without text", () => {
  const nodes = contextNodes(null);
  const bound = { ...nodes.other, values: { content: "By --post.author--" } };
  assert.equal(inlineTextField(bound, textComponent, nodes, parentsOf), null);
  const number = { ...nodes.other, values: { content: 3 } };
  assert.equal(inlineTextField(number, textComponent, nodes, parentsOf), null);
  assert.equal(
    inlineTextField(nodes.other, { fields: {} }, nodes, parentsOf),
    null,
  );
  assert.equal(
    inlineTextField(
      nodes.other,
      { content_field: "level", fields: textComponent.fields },
      nodes,
      parentsOf,
    ),
    null,
  );
  assert.equal(
    inlineTextField(
      nodes.other,
      { content_field: "content", fields: { content: { type: "long_text" } } },
      nodes,
      parentsOf,
    ),
    "content",
  );
  const empty = { ...nodes.other, values: {} };
  assert.equal(
    inlineTextField(empty, textComponent, nodes, parentsOf),
    "content",
  );
});

test("dataChoices lists a database source's fields", () => {
  const nodes = contextNodes({
    type: "Internal",
    source: "posts",
    context: "post",
  });
  const mapping = {
    posts: { title: { type: "CharField" }, pk: { type: "AutoField" } },
  };
  const choices = dataChoices("title", nodes, parentsOf, mapping);
  assert.deepEqual(
    choices.map((c) => c.expression),
    ["--post.pk--", "--post.title--"],
  );
  assert.equal(choices[0].group, "post (Internal: posts)");
});

test("dataChoices for paginated, JSON and unnamed contexts", () => {
  const paged = contextNodes({
    type: "Internal",
    source: "posts",
    context: "posts",
    query: { pagination: { key: "p" } },
  });
  const expressions = dataChoices("title", paged, parentsOf, {}).map(
    (c) => c.expression,
  );
  assert.ok(expressions.includes("--posts.items--"));
  assert.ok(expressions.includes("--posts.pagination.total--"));

  const json = contextNodes({
    type: "Json",
    source: "team.json",
    context: "team",
  });
  assert.deepEqual(
    dataChoices("title", json, parentsOf, {}).map((c) => c.expression),
    ["--team--"],
  );

  const unnamed = contextNodes({
    type: "Json",
    source: "team.json",
    context: "",
  });
  assert.deepEqual(dataChoices("title", unnamed, parentsOf, {}), []);
  assert.deepEqual(dataChoices("other", json, parentsOf, {}), []);
});

test("dataChoices: the nearest context of a name wins", () => {
  const nodes = contextNodes({
    type: "Json",
    source: "outer.json",
    context: "item",
  });
  nodes.card = {
    ...nodes.card,
    data_context: {
      type: "Context",
      source: "--item.children--",
      context: "item",
    },
  };
  const choices = dataChoices("title", nodes, parentsOf, {});
  assert.equal(choices.length, 1);
  assert.equal(choices[0].group, "item (Context: --item.children--)");
});

test("insertAt replaces the selection and returns the caret", () => {
  assert.deepEqual(insertAt("Hello world", "--x--", 6, 11), {
    value: "Hello --x--",
    caret: 11,
  });
  assert.deepEqual(insertAt("abc", "-", 1, 1), { value: "a-bc", caret: 2 });
  assert.deepEqual(insertAt("abc", "!", null, null), {
    value: "abc!",
    caret: 4,
  });
  assert.deepEqual(insertAt("abc", "!", 99, 5), { value: "abc!", caret: 4 });
});

test("nodeLabel names a layout's page content node", () => {
  assert.equal(
    nodeLabel(
      { values: { "layout-content": true } },
      { metadata: { label: "Row" } },
      false,
    ),
    "Page content",
  );
});
