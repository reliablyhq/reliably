import { test } from "uvu";
import * as assert from "uvu/assert";
import fetchMock from "fetch-mock";

import { cleanStores } from "nanostores";
import {
  isLoggedIn,
  authenticationToken,
  tryLogin,
  tryLogout,
} from "../src/stores/user";
import type { UserJsonResponse } from "@/types/user";

test.after.each(() => {
  cleanStores(isLoggedIn);
});

test("isLoggedIn is false by default", async () => {
  const expected: boolean = false;
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is true after login", async () => {
  const expected: boolean = true;
  await tryLogin("github");
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after logout", async () => {
  const expected: boolean = false;
  await tryLogin("github");
  await tryLogout();
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("user stays logged if API call fails", async () => {
  const expected: boolean = false;
  fetchMock.mock("https://jsonplaceholder.typicode.com/users/1", 500);
  await tryLogin("github");
  const x = isLoggedIn.get();
  assert.is(x, expected);
});

test.run();
