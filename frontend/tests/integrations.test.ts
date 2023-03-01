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
  integrations,
  fetchIntegrations,
  integration,
  createIntegration,
  deleteIntegration,
  fetchIntegration,
} from "../src/stores/integrations";
import { notifications } from "../src/stores/notifications";
import { organizationToken } from "../src/stores/user";

import type {
  Integration,
  IntegrationsApiJsonResponse,
  IntegrationsPage,
} from "@/types/integrations";

import type { Notification } from "@/types/ui-types";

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
  cleanStores(integration, integrations);
  fetchMock.restore();
});

test("fetch first page of integrations", async () => {
  const mockResponse: IntegrationsApiJsonResponse = JSON.parse(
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
