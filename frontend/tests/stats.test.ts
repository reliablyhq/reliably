import { test } from "uvu";
import * as assert from "uvu/assert";
import fetchMock from "fetch-mock";

import { cleanStores } from "nanostores";
import { stats, loadStats } from "../src/stores/stats";
import type { Stats, StatsApiJsonResponse } from "@/types/stats";

test.after.each(() => {
  cleanStores(stats);
});

test("empty stats are empty", () => {
  const expected: Stats = {
    experiments: null,
    executions: null,
    objectives: null,
    state: "empty",
  };
  const x = stats.get();
  assert.equal(x, expected);
});

test("fetch errors are caught", async () => {
  const expected: string = "error";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/stats",
    500
  );
  await loadStats();
  const x = stats.get();
  assert.is(x.state, expected);
});

test("fetch stats", async () => {
  const json: StatsApiJsonResponse = {
    experiments: 24,
    executions: {
      day: 7,
      week: 52,
      month: 198,
    },
    objectives: 17,
    id: "1",
  };
  const expected: Stats = {
    experiments: 24,
    executions: {
      day: 7,
      week: 52,
      month: 198,
    },
    objectives: 17,
    state: "ready",
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/stats",
    json,
    { overwriteRoutes: true }
  );
  await loadStats();
  const x = stats.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test.run();
