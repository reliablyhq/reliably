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
  isLoggedIn,
  authenticationToken,
  tryLogin,
  tryLogout,
} from "../src/stores/user";
import type { UserJsonResponse } from "@/types/user";

test.before.each(() => {
  useTestStorageEngine();
  setTestStorageKey("authentication_token", "");
});

test.after.each(() => {
  cleanTestStorage();
  cleanStores(isLoggedIn, authenticationToken);
});

test("isLoggedIn is false by default", async () => {
  const expected: boolean = false;
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is true after login", async () => {
  const expected: boolean = true;
  const loginApiResponse: UserJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/user/user.txt"), "utf-8")
  ) as unknown as UserJsonResponse;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse
  );
  await tryLogin("github");
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after logout", async () => {
  const expected: boolean = false;
  const loginApiResponse: UserJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/user/user.txt"), "utf-8")
  ) as unknown as UserJsonResponse;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin("github");
  await tryLogout();
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after login fails", async () => {
  const expected: boolean = false;
  await tryLogin("google");
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("authenticationToken is empty by default", async () => {
  const expected: string = "";
  const x = authenticationToken.get();
  assert.equal(x, expected);
});

test("authenticationToken is set after login", async () => {
  const loginApiResponse: UserJsonResponse = JSON.parse(
    readFileSync(join(__dirname, "./data/user/user.txt"), "utf-8")
  ) as unknown as UserJsonResponse;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  const expected: string = "yolo";
  await tryLogin("github");
  const x = authenticationToken.get();
  assert.equal(x, expected);
});

test("authenticationToken is empty after logout", async () => {
  const expected: string = "";
  await tryLogin("github");
  await tryLogout();
  const x = authenticationToken.get();
  assert.equal(x, expected);
});

test("authenticationToken is empty after login fails", async () => {
  const expected: string = "";
  await tryLogin("google");
  const x = authenticationToken.get();
  assert.equal(x, expected);
});

test("user stays logged out if API call fails", async () => {
  const expected: boolean = false;
  fetchMock.mock("https://jsonplaceholder.typicode.com/users/1", 500, {
    overwriteRoutes: true,
  });
  await tryLogin("github");
  const x = isLoggedIn.get();
  assert.is(x, expected);
});

test.run();
