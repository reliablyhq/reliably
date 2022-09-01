import { test } from "uvu";
import * as assert from "uvu/assert";
import fetchMock from "fetch-mock";

import { cleanStores } from "nanostores";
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

test.after.each(() => {
  cleanStores(execution, executions);
});

test("fetch one execution", async () => {
  const expected: Execution = {
    createdAt: "2022-08-23T12:53:22.720Z",
    result: "Northeast",
    experimentName:
      "Accusantium consequatur occaecati nulla harum facilis quis voluptatibus.",
    id: "1",
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/executions/1",
    expected
  );
  await fetchExecution("1");
  const x = execution.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch first page of executions", async () => {
  const mockResponse: ExecutionsApiJsonResponse = {
    items: [
      {
        createdAt: "2022-08-24T11:15:07.121Z",
        result: "East",
        experimentName: "Rerum ut eius voluptatibus ullam quia qui.",
        id: "96",
      },
      {
        createdAt: "2022-08-24T11:08:41.266Z",
        result: "Northeast",
        experimentName: "Tenetur error id pariatur.",
        id: "33",
      },
      {
        createdAt: "2022-08-24T11:05:48.244Z",
        result: "Southwest",
        experimentName:
          "Reprehenderit ut sit vel voluptates vitae recusandae iure rerum.",
        id: "11",
      },
      {
        createdAt: "2022-08-24T10:23:00.200Z",
        result: "East",
        experimentName: "Ea aut et et vitae aperiam dolores.",
        id: "77",
      },
      {
        createdAt: "2022-08-24T09:58:17.955Z",
        result: "Northeast",
        experimentName:
          "Occaecati doloribus reiciendis consequatur molestiae quia.",
        id: "23",
      },
      {
        createdAt: "2022-08-24T09:39:19.782Z",
        result: "Northwest",
        experimentName:
          "Aut dignissimos facere consequatur quia accusamus eum.",
        id: "82",
      },
      {
        createdAt: "2022-08-24T09:17:07.166Z",
        result: "Northwest",
        experimentName:
          "Veniam reprehenderit esse incidunt quos tempore dolor.",
        id: "75",
      },
      {
        createdAt: "2022-08-24T09:11:59.349Z",
        result: "Northeast",
        experimentName: "Molestias in libero laudantium ipsam voluptates.",
        id: "72",
      },
      {
        createdAt: "2022-08-24T08:33:59.065Z",
        result: "West",
        experimentName: "Sed sapiente deserunt nam.",
        id: "91",
      },
      {
        createdAt: "2022-08-24T08:13:43.087Z",
        result: "Southeast",
        experimentName: "Earum perspiciatis sint dolore.",
        id: "87",
      },
    ],
    count: 97,
  };
  const expected: ExecutionsPage = {
    page: 1,
    executions: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/executions?page=1&limit=10&sortBy=createdAt&order=desc",
    mockResponse
  );
  await fetchExecutions(1);
  const x = executions.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test("fetch executions list for one experiment", async () => {
  const mockResponse: ExecutionsApiJsonResponse = {
    items: [
      {
        createdAt: "2022-08-24T10:18:21.048Z",
        result: "North",
        experimentName: "Rerum illum quod quia quia sint officiis.",
        id: "79",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T10:03:06.332Z",
        result: "South",
        experimentName: "Autem rem fugit illum modi quae.",
        id: "1",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T09:13:29.008Z",
        result: "South",
        experimentName: "Quibusdam eos eum harum.",
        id: "55",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T08:19:11.853Z",
        result: "South",
        experimentName:
          "Tempora fuga cum sed enim qui impedit quae tempora omnis.",
        id: "31",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T04:47:15.241Z",
        result: "East",
        experimentName:
          "Qui voluptatum at perferendis laborum voluptate voluptates voluptatem sint.",
        id: "91",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T04:23:08.595Z",
        result: "Southeast",
        experimentName: "Iure ipsa eligendi.",
        id: "13",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T04:20:38.825Z",
        result: "Northeast",
        experimentName:
          "Deserunt repellendus et unde sunt reiciendis eos iure distinctio iure.",
        id: "25",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T03:48:49.473Z",
        result: "East",
        experimentName:
          "Mollitia quae doloribus aliquid deleniti est temporibus.",
        id: "7",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T03:48:49.049Z",
        result: "North",
        experimentName:
          "Asperiores voluptatem facere vitae reprehenderit dolorem veritatis id porro tempore.",
        id: "67",
        experimentId: "1",
      },
      {
        createdAt: "2022-08-24T02:52:02.312Z",
        result: "North",
        experimentName: "Tempore in fuga voluptas.",
        id: "73",
        experimentId: "1",
      },
    ],
    count: 16,
  };
  const expected: ExecutionsPage = {
    page: 1,
    executions: mockResponse.items,
    total: mockResponse.count,
    isReady: true,
  };
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/experiments/1/executions?page=1&limit=10&sortBy=createdAt&order=desc",
    mockResponse
  );
  await fetchExecutions(1, "1");
  const x = executions.get();
  assert.equal(x, expected);
  fetchMock.restore();
});

test.run();
