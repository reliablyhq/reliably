import { test } from "uvu";
import * as assert from "uvu/assert";
import fetchMock from "fetch-mock";
// import * as readFile from "../src/utils/readFile";
import { readFileSync } from "fs";
import { join } from "path";

import { cleanStores } from "nanostores";
import {
  experiment,
  fetchExperiment,
  experiments,
  fetchExperiments,
} from "../src/stores/experiments";
import type {
  Experiment,
  ExperimentsApiJsonResponse,
  ExperimentsPage,
} from "@/types/experiments";

test.after.each(() => {
  cleanStores(experiment, experiments);
});

test("fetch one experiment", async () => {
  const expected: Experiment = JSON.parse(
    readFileSync(join(__dirname, "./data/experiments/single.txt"), "utf-8")
  ) as unknown as Experiment;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/experiments/1",
    expected
  );
  await fetchExperiment("1");
  const x = experiment.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch first page of experiments", async () => {
  const mockResponse: ExperimentsApiJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/experiments/first-page.txt"), "utf-8")
  ) as unknown as ExperimentsApiJsonResponse;
  const expected: ExperimentsPage = {
    page: 1,
    experiments: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/experiments?page=1&limit=10&sortBy=extensions[0].lastExecution&order=desc",
    mockResponse
  );
  await fetchExperiments(1);
  const x = experiments.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch second (and last) page of experiments", async () => {
  const mockResponse: ExperimentsApiJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/experiments/second-page.txt"), "utf-8")
  ) as unknown as ExperimentsApiJsonResponse;
  const expected: ExperimentsPage = {
    page: 2,
    experiments: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/experiments?page=2&limit=10&sortBy=extensions[0].lastExecution&order=desc",
    mockResponse
  );
  await fetchExperiments(2);
  const x = experiments.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test.run();
