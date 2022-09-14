import { test } from "uvu";
import * as assert from "uvu/assert";
import fetchMock from "fetch-mock";
import { readFileSync } from "fs";
import { join } from "path";

import { cleanStores } from "nanostores";
import {
  useTestStorageEngine,
  setTestStorageKey,
  cleanTestStorage,
  getTestStorage,
} from "@nanostores/persistent";
import {
  execution,
  fetchExecution,
  executions,
  fetchExecutions,
} from "../src/stores/executions";
import type {
  Execution,
  ExecutionsApiJsonResponse,
  ExecutionsPage,
} from "@/types/executions";

import { organizationToken } from "../src/stores/user";

test.before.each(() => {
  useTestStorageEngine();
  organizationToken.set("1");
  setTestStorageKey("reliably:context", "1");
});

test.after.each(() => {
  cleanTestStorage();
  cleanStores(execution, executions);
});

test("fetch one execution", async () => {
  const expected: Execution = JSON.parse(
    readFileSync(
      join(__dirname, "./data/executions/single-execution.txt"),
      "utf-8"
    )
  ) as unknown as Execution;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/executions/1",
    expected
  );
  await fetchExecution("1");
  const x = execution.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch first page of executions", async () => {
  const mockResponse: ExecutionsApiJsonResponse = JSON.parse(
    readFileSync(
      join(__dirname, "./data/executions/single-execution.txt"),
      "utf-8"
    )
  ) as unknown as ExecutionsApiJsonResponse;
  const expected: ExecutionsPage = {
    page: 1,
    executions: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/executions?page=1&limit=10",
    mockResponse
  );
  await fetchExecutions(1);
  const x = executions.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch executions list for one experiment", async () => {
  const mockResponse: ExecutionsApiJsonResponse = JSON.parse(
    readFileSync(
      join(__dirname, "./data/executions/experiment-executions-page.txt"),
      "utf-8"
    )
  ) as unknown as ExecutionsApiJsonResponse;
  const expected: ExecutionsPage = {
    page: 1,
    executions: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/experiments/1/executions?page=1&limit=10",
    mockResponse
  );
  await fetchExecutions(1, "1");
  const x = executions.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test.run();
