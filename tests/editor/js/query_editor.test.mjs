// Tests of the query editor's parts (run: node --test tests/editor/js/*.test.mjs).
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  joinQuery,
  splitQuery,
} from "../../../src/mcms/editor/static/mcms_editor/widgets/query_editor.js";

test("a query survives being split and joined", () => {
  const query = {
    lookup: { field: "title", value: "--url.title--" },
    required: true,
    filter: [{ field: "country", op: "eq", value: "Malta" }],
    order: ["-published_at", "title"],
    limit: 3,
    pagination: { key: "dests", per_page: 6 },
    custom: { keep: ["me"] },
  };
  assert.deepEqual(joinQuery(splitQuery(query)), query);
});

test("unknown properties are kept apart, after the known parts", () => {
  const parts = splitQuery({ limit: 2, extra: 1 });
  assert.deepEqual(parts.rest, { extra: 1 });
  assert.deepEqual(Object.keys(joinQuery(parts)), ["limit", "extra"]);
});

test("empty rows and an empty limit are left out", () => {
  const parts = splitQuery({});
  parts.filter = [{ field: " ", op: "eq", value: "x" }];
  parts.order = [{ field: "", desc: false }];
  parts.limit = "";
  assert.deepEqual(joinQuery(parts), { filter: [], order: [] });
});

test("'is one of' values are a list, 'is empty' a boolean", () => {
  const parts = splitQuery({
    filter: [
      { field: "country", op: "in", value: ["Malta", "Gozo"] },
      { field: "image", op: "isnull", value: true },
    ],
  });
  assert.equal(parts.filter?.[0].value, "Malta, Gozo");
  assert.deepEqual(joinQuery(parts).filter, [
    { field: "country", op: "in", value: ["Malta", "Gozo"] },
    { field: "image", op: "isnull", value: true },
  ]);
});
