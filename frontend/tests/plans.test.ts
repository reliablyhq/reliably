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
} from "@nanostores/persistent";
import {
  plan,
  fetchPlan,
  createPlan,
  plans,
  fetchPlans,
} from "../src/stores/plans";

import type {
  Plan,
  PlansApiJsonResponse,
  PlansPage,
  PlanCreate,
} from "@/types/plans";

import { organizationToken } from "../src/stores/user";

test.before(() => {
  const PUBLIC_API_URL: string = "https://62ff903e9350a1e548e1952e.mockapi.io";
});

test.before.each(() => {
  useTestStorageEngine();
  organizationToken.set("1");
  setTestStorageKey("reliably:context", "1");
});

test.after.each(() => {
  cleanTestStorage();
  cleanStores(plan, plans);
});

test("fetch one plan", async () => {
  const expected: Plan = JSON.parse(
    readFileSync(join(__dirname, "./data/plans/single.json"), "utf-8")
  );
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/plans/44a4b19e-0209-4f87-8778-77d0fcb6b9a2",
    expected
  );
  await fetchPlan("44a4b19e-0209-4f87-8778-77d0fcb6b9a2");
  const x = plan.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch first page of plans", async () => {
  const mockResponse: PlansApiJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/plans/first-page.json"), "utf-8")
  );
  const expected: PlansPage = {
    page: 1,
    plans: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/plans?page=1&limit=10",
    mockResponse
  );
  await fetchPlans(1);
  const x = plans.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch second (and last) page of plans", async () => {
  const mockResponse: PlansApiJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/plans/second-page.json"), "utf-8")
  );
  const expected: PlansPage = {
    page: 2,
    plans: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/plans?page=2&limit=10",
    mockResponse
  );
  await fetchPlans(2);
  const x = plans.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("create plan", async () => {
  const newPlan: PlanCreate = {
    environment: {
      provider: "gcp",
    },
    deployment: {
      deployment_id: "acee6165-7b88-4d9c-aa85-0c15406be726",
    },
    schedule: {
      type: "now",
    },
    experiments: ["5653c16d-1e17-44b4-9f12-2fea9b246749"],
  };
  const expected: Plan = {
    id: "44a4b19e-0209-4f87-8778-77d0fcb6b9a2",
    created_date: "2022-09-29T10:59:19.528904+00:00",
    definition: {
      environment: {
        provider: "gcp",
      },
      deployment: {
        deployment_id: "acee6165-7b88-4d9c-aa85-0c15406be726",
      },
      schedule: {
        type: "now",
      },
      experiments: ["5653c16d-1e17-44b4-9f12-2fea9b246749"],
    },
    ref: "5fea8ac986f549b7c68ce1c80cb0c73a",
    status: "creating",
    error: null,
  };
  fetchMock.post(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/plans",
    expected
  );
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/plans/44a4b19e-0209-4f87-8778-77d0fcb6b9a2",
    expected
  );
  await createPlan(newPlan);
  await fetchPlan("44a4b19e-0209-4f87-8778-77d0fcb6b9a2");
  const x = plan.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("catch error while creating plan", async () => {
  const newPlan: PlanCreate = {
    environment: {
      provider: "gcp",
    },
    deployment: {
      deployment_id: "acee6165-7b88-4d9c-aa85-0c15406be726",
    },
    schedule: {
      type: "now",
    },
    experiments: ["5653c16d-1e17-44b4-9f12-2fea9b246749"],
  };
  const expected: Plan = {
    id: "44a4b19e-0209-4f87-8778-77d0fcb6b9a2",
    created_date: "2022-09-29T10:59:19.528904+00:00",
    definition: {
      environment: {
        provider: "gcp",
      },
      deployment: {
        deployment_id: "acee6165-7b88-4d9c-aa85-0c15406be726",
      },
      schedule: {
        type: "now",
      },
      experiments: ["5653c16d-1e17-44b4-9f12-2fea9b246749"],
    },
    ref: "5fea8ac986f549b7c68ce1c80cb0c73a",
    status: "creating",
    error: null,
  };
  fetchMock.post(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/plans",
    500
  );
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments/9348424d-ece9-4a43-9cbf-753a425c74d9",
    expected
  );
  await createPlan(newPlan);
  await fetchPlan(expected.id!);
  const x = plan.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test.run();
