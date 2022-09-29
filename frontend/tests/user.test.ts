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
  user,
  isLoggedIn,
  organizationToken,
  tryLogin,
  tryLogout,
  updateUserEmail,
} from "../src/stores/user";
import type { User } from "@/types/user";

const loginApiResponse: User = JSON.parse(
  readFileSync(join(__dirname, "./data/user/user.json"), "utf-8")
) as unknown as User;
const context: string = "5425208f-3e11-4175-9e17-1a32989577ab";
const emptyUser: User = {
  profile: {
    email: "",
    username: "",
  },
  orgs: [],
};
const testUser: User = {
  profile: {
    username: "Chyna",
    email: "Breanna74@yahoo.com",
  },
  orgs: [
    {
      id: "5425208f-3e11-4175-9e17-1a32989577ab",
      name: "Shannon",
      created_date: "2022-09-12T22:45:30.229Z",
    },
  ],
};

test.before.each(() => {
  useTestStorageEngine();
  cleanTestStorage();
  // setTestStorageKey("reliably:context", "");
  // setTestStorageKey("user:", JSON.stringify(emptyUser));
});

test.after.each(() => {
  cleanStores(isLoggedIn, organizationToken, user);
  fetchMock.restore();
});

// Start isLoggedIn tests
test("isLoggedIn is false by default", async () => {
  const expected: boolean = false;
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is true after login", async () => {
  const expected: boolean = true;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after logout", async () => {
  const expected: boolean = false;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  await tryLogout();
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after login fails", async () => {
  const expected: boolean = false;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    500
  );
  await tryLogin(context);
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

// token-related tests
test("token is empty by default", async () => {
  const expected: string = "";
  const x = organizationToken.get();
  assert.equal(x, expected);
});

test("token is set after login", async () => {
  const expected: string = "5425208f-3e11-4175-9e17-1a32989577ab";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  const x = organizationToken.get();
  assert.equal(x, expected);
});

test("token is stored locally after login", async () => {
  const expected: string = "5425208f-3e11-4175-9e17-1a32989577ab";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  const storage = getTestStorage();
  const x = storage["reliably:context"];
  assert.equal(x, expected);
});

test("token is empty after logout", async () => {
  const expected: string = "";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  await tryLogout();
  const x = organizationToken.get();
  assert.equal(x, expected);
});

test("local token is deleted after logout", async () => {
  const expected: string = "";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  await tryLogout();
  const storage = getTestStorage();
  const x = storage["reliably:context"];
  assert.equal(x, expected);
});

test("token is empty after login fails", async () => {
  const expected: string = "";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    500
  );
  await tryLogin(context);
  const x = organizationToken.get();
  assert.equal(x, expected);
});

//user tests
test("user is empty by default", async () => {
  const expected: User = emptyUser;
  const x: User = user.get();
  assert.equal(x, expected);
});

test("user is set after login", async () => {
  const expected: User = testUser;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  const x: User = user.get();
  assert.equal(x, expected);
});

test("user is stored locally after login", async () => {
  const expected: User = testUser;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  const storage = getTestStorage();
  const x: User = JSON.parse(storage["reliably:user"]);
  assert.equal(x, expected);
});

test("user is empty after logout", async () => {
  const expected: User = emptyUser;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  await tryLogout();
  const x = user.get();
  assert.equal(x, expected);
});

test("local user is deleted after logout", async () => {
  const expected: User = emptyUser;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  await tryLogout();
  const storage = getTestStorage();
  const x: User = JSON.parse(storage["reliably:user"]);
  assert.equal(x, expected);
});

test("user is empty after login fails", async () => {
  const expected: User = emptyUser;
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    500
  );
  await tryLogin(context);
  const x = user.get();
  assert.equal(x, expected);
});

test("user email is updated", async () => {
  const expected: string = "marc.perrien@gmail.com";
  fetchMock.mock(
    "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info",
    loginApiResponse
  );
  await tryLogin(context);
  await updateUserEmail("marc.perrien@gmail.com");
  const storage = getTestStorage();
  const u: User = JSON.parse(storage["reliably:user"]);
  const x: string = u.profile.email;
  assert.equal(x, expected);
});

// ================= WARNING

// test("unauthorized user is redirected to login", async () => {
//   const expected: string = "/login";
//   fetchMock.mock("https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info", 401);
//   await tryLogin(context);
//   // const url = "/login";
//   // Object.defineProperty(window, "location", {
//   //   value: new URL(url),
//   // });
//   // window.location.href = url;
//   const x = window.location.href;
//   console.log(x);
//   assert.equal(x, expected);
// });

test.run();
