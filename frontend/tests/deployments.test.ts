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
  deployment,
  fetchDeployment,
  createDeployment,
  deployments,
  fetchDeployments,
} from "../src/stores/deployments";

import type {
  Deployment,
  DeploymentsApiJsonResponse,
  DeploymentsPage,
} from "@/types/deployments";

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
  cleanStores(deployment, deployments);
});

test("fetch one deployment", async () => {
  const expected: Deployment = JSON.parse(
    readFileSync(join(__dirname, "./data/deployments/single.json"), "utf-8")
  ) as unknown as Deployment;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments/2",
    expected
  );
  await fetchDeployment("2");
  const x = deployment.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch first page of deployments", async () => {
  const mockResponse: DeploymentsApiJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/deployments/first-page.json"), "utf-8")
  ) as unknown as DeploymentsApiJsonResponse;
  const expected: DeploymentsPage = {
    page: 1,
    deployments: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments?page=1&limit=10",
    mockResponse
  );
  await fetchDeployments(1);
  const x = deployments.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch second (and last) page of deployments", async () => {
  const mockResponse: DeploymentsApiJsonResponse = JSON.parse(
    readFileSync(
      join(__dirname, "./data/deployments/second-page.json"),
      "utf-8"
    )
  ) as unknown as DeploymentsApiJsonResponse;
  const expected: DeploymentsPage = {
    page: 2,
    deployments: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments?page=2&limit=10",
    mockResponse
  );
  await fetchDeployments(2);
  const x = deployments.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("create deployment", async () => {
  const newDeployment: Deployment = {
    name: "test deployment",
    definition: {
      type: "github",
      repo: "https://github.com/reliablyhq/reliably",
      name: "staging",
      token: "abc",
    },
  };
  const expected: Deployment = {
    name: "test deployment",
    definition: {
      type: "github",
      repo: "https://github.com/reliablyhq/reliably",
      name: "staging",
      token: "abc",
    },
    id: "9348424d-ece9-4a43-9cbf-753a425c74d9",
    org_id: "ce4e266e-652c-43f4-95cf-167599f11c97",
    created_date: "2022-09-14T16:19:17.227Z",
  };
  fetchMock.post(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments",
    expected
  );
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments/9348424d-ece9-4a43-9cbf-753a425c74d9",
    expected
  );
  await createDeployment(newDeployment);
  await fetchDeployment("9348424d-ece9-4a43-9cbf-753a425c74d9");
  const x = deployment.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("catch error while creating deployment", async () => {
  const newDeployment: Deployment = {
    name: "test deployment",
    definition: {
      type: "github",
      repo: "https://github.com/reliablyhq/reliably",
      name: "staging",
      token: "abc",
    },
  };
  const expected: Deployment = {
    name: "test deployment",
    definition: {
      type: "github",
      repo: "https://github.com/reliablyhq/reliably",
      name: "staging",
      token: "abc",
    },
    id: "9348424d-ece9-4a43-9cbf-753a425c74d9",
    org_id: "ce4e266e-652c-43f4-95cf-167599f11c97",
    created_date: "2022-09-14T16:19:17.227Z",
  };
  fetchMock.post(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments",
    500
  );
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/1/deployments/9348424d-ece9-4a43-9cbf-753a425c74d9",
    expected
  );
  await createDeployment(newDeployment);
  await fetchDeployment(expected.id!);
  const x = deployment.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test.run();
