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
import type { User, UserJsonResponse } from "@/types/user";

const loginApiResponse: UserJsonResponse = JSON.parse(
  readFileSync(join(__dirname, "./data/user/user.txt"), "utf-8")
) as unknown as UserJsonResponse;
const context: string = "aefc102c-4ebb-49d4-ac2e-d0621a37a658";
const emptyUser: User = {
  id: "",
  username: "",
  email: "",
  workspace: "",
};
const testUser: User = {
  id: "1",
  username: "Bret",
  email: "Sincere@april.biz",
  workspace: "hildegard.org",
};

test.before.each(() => {
  useTestStorageEngine();
  setTestStorageKey("reliably:context", "");
});

test.after.each(() => {
  cleanTestStorage();
  cleanStores(isLoggedIn, organizationToken);
});

// Start isLoggedIn tests
test("isLoggedIn is false by default", async () => {
  const expected: boolean = false;
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is true after login", async () => {
  const expected: boolean = true;
  // const loginApiResponse: UserJsonResponse = JSON.parse(
  //   readFileSync(join(__dirname, "./data/user/user.txt"), "utf-8")
  // ) as unknown as UserJsonResponse;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after logout", async () => {
  const expected: boolean = false;
  // const loginApiResponse: UserJsonResponse = JSON.parse(
  //   readFileSync(join(__dirname, "./data/user/user.txt"), "utf-8")
  // ) as unknown as UserJsonResponse;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  await tryLogout();
  const x = isLoggedIn.get();
  assert.equal(x, expected);
});

test("isLoggedIn is false after login fails", async () => {
  const expected: boolean = false;
  fetchMock.mock("https://jsonplaceholder.typicode.com/users/1", 500, {
    overwriteRoutes: true,
  });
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
  const expected: string = "aefc102c-4ebb-49d4-ac2e-d0621a37a658";
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  const x = organizationToken.get();
  assert.equal(x, expected);
});

test("token is stored locally after login", async () => {
  const expected: string = "aefc102c-4ebb-49d4-ac2e-d0621a37a658";
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  const storage = getTestStorage();
  const x = storage["reliably:context"];
  assert.equal(x, expected);
});

test("token is empty after logout", async () => {
  const expected: string = "";
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  await tryLogout();
  const x = organizationToken.get();
  assert.equal(x, expected);
});

test("local token is deleted after logout", async () => {
  const expected: string = "";
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  await tryLogout();
  const storage = getTestStorage();
  const x = storage["reliably:context"];
  assert.equal(x, expected);
});

test("token is empty after login fails", async () => {
  const expected: string = "";
  fetchMock.mock("https://jsonplaceholder.typicode.com/users/1", 500, {
    overwriteRoutes: true,
  });
  await tryLogin(context);
  const x = organizationToken.get();
  assert.equal(x, expected);
});

//user tests
test("user is empty by default", async () => {
  const expected: User = emptyUser;
  const x = user.get();
  assert.equal(x, expected);
});

test("user is set after login", async () => {
  const expected: User = testUser;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  const x = user.get();
  assert.equal(x, expected);
});

test("user is stored locally after login", async () => {
  const expected: User = testUser;
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  const storage = getTestStorage();
  const localId: string = storage["user:id"] || "";
  const localUsername: string = storage["user:username"] || "";
  const localEmail: string = storage["user:email"] || "";
  const localWorkspace: string = storage["user:workspace"] || "";
  const x = {
    id: localId,
    username: localUsername,
    email: localEmail,
    workspace: localWorkspace,
  };
  assert.equal(x, expected);
});

test("user is empty after logout", async () => {
  const expected: User = emptyUser;
  // fetchMock.mock(
  //   "https://jsonplaceholder.typicode.com/users/1",
  //   loginApiResponse,
  //   { overwriteRoutes: true }
  // );
  await tryLogin(context);
  await tryLogout();
  const x = user.get();
  assert.equal(x, expected);
});

test("local user is deleted after logout", async () => {
  const expected: User = emptyUser;
  // fetchMock.mock(
  //   "https://jsonplaceholder.typicode.com/users/1",
  //   loginApiResponse,
  //   { overwriteRoutes: true }
  // );
  await tryLogin(context);
  await tryLogout();
  const storage = getTestStorage();
  const x = {
    id: storage["user:id"] || "",
    username: storage["user:username"] || "",
    email: storage["user:email"] || "",
    workspace: storage["user:workspace"] || "",
  };
  assert.equal(x, expected);
});

test("user is empty after login fails", async () => {
  const expected: User = emptyUser;
  fetchMock.mock("https://jsonplaceholder.typicode.com/users/1", 500, {
    overwriteRoutes: true,
  });
  await tryLogin(context);
  const x = user.get();
  assert.equal(x, expected);
});

test("user email is updated", async () => {
  const expected: string = "marc.perrien@gmail.com";
  fetchMock.mock(
    "https://jsonplaceholder.typicode.com/users/1",
    loginApiResponse,
    { overwriteRoutes: true }
  );
  await tryLogin(context);
  await updateUserEmail("marc.perrien@gmail.com");
  const storage = getTestStorage();
  const x = storage["user:email"];
  assert.equal(x, expected);
});

// test("unauthorized user is redirected to login", async () => {
//   const expected: string = "/login";
//   fetchMock.mock("https://jsonplaceholder.typicode.com/users/1", 401, {
//     overwriteRoutes: true,
//   });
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
