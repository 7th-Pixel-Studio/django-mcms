// Tests of what data an element can read (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  contextSourceChoices,
  dataChoices,
  describeContexts,
  lookupFields,
  paginationKeys,
  sourceFields,
  urlParameters,
} from "../../../src/mcms/editor/static/mcms_editor/core/data.js";

const MAPPING = {
  destinations: {
    title: { type: "text", lookup: true },
    country: { type: "text", lookup: false },
  },
};

// root > list (dests, paginated) > card (dest: --dests.items--) > text
const NODES = {
  root: { data_context: null },
  list: {
    data_context: {
      type: "Internal",
      source: "destinations",
      context: "dests",
      query: { pagination: { key: "", per_page: 6 } },
    },
  },
  card: {
    data_context: {
      type: "Context",
      source: "--dests.items--",
      context: "dest",
      query: {},
    },
  },
  text: { data_context: null },
  other: { data_context: null },
};
const PARENTS = {
  root: null,
  list: "root",
  card: "list",
  text: "card",
  other: "root",
};

test("a source's fields and lookup fields start with pk", () => {
  assert.deepEqual(sourceFields(MAPPING, "destinations"), [
    "pk",
    "title",
    "country",
  ]);
  assert.equal(sourceFields(MAPPING, "missing"), null);
  assert.deepEqual(lookupFields(MAPPING, "destinations"), ["pk", "title"]);
});

test("a Context source has the fields of the records it reads", () => {
  const contexts = describeContexts("text", NODES, PARENTS, MAPPING);
  assert.deepEqual(
    contexts.map((info) => info.name),
    ["dest", "dests"],
  );
  assert.deepEqual(contexts[0].recordFields, ["pk", "title", "country"]);
  assert.equal(contexts[1].paginated, true);
  assert.equal(contexts[1].paginationKey, "dests");
});

test("Insert data offers nested fields, pagination and URL parameters", () => {
  const choices = dataChoices(
    "text",
    NODES,
    PARENTS,
    MAPPING,
    "/dests/<title>/",
  );
  const expressions = choices.map((choice) => choice.expression);
  assert.ok(expressions.includes("--dest.title--"));
  assert.ok(expressions.includes("--dests.items--"));
  assert.ok(expressions.includes("--dests.pagination.pages--"));
  assert.ok(expressions.includes("--url.title--"));
});

test("a Context source is chosen from what the ancestors loaded", () => {
  const contexts = describeContexts("card", NODES, PARENTS, MAPPING, {
    includeSelf: false,
  });
  assert.deepEqual(
    contextSourceChoices(contexts).map(([value]) => value),
    ["--dests.items--"],
  );
});

test("pagination keys are the names of paginated contexts", () => {
  assert.deepEqual(
    paginationKeys("other", NODES, PARENTS).map(([key]) => key),
    ["dests"],
  );
});

test("URL parameters are read from the page path", () => {
  assert.deepEqual(urlParameters("/dests/<title>/<int:year>/"), [
    "title",
    "year",
  ]);
  assert.deepEqual(urlParameters("/about/"), []);
  assert.deepEqual(urlParameters(null), []);
});
