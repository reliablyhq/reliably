
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, action, task } from "nanostores";
// Since we need to use "localStorage", we need nanostores persistent
import { persistentAtom } from "@nanostores/persistent";
import type { UserJsonResponse } from "@/types/user";

export const isLoggedIn = atom<boolean>(false);
export const authenticationToken = persistentAtom<string>(
  "authentication_token",
  ""
);

export const mutateIsLoggedIn = action(
  isLoggedIn,
  "mutateIsLoggedIn",
  (store, isLoggedIn: boolean) => {
    store.set(isLoggedIn);
    return store.get();
  }
);

export const tryLogin = async (provider: string) => {
  await task(async () => {
    try {
      const response = await fetch(
        "https://jsonplaceholder.typicode.com/users/1"
      );
      const result: UserJsonResponse = await response.json();
      let pwd: string = "bret";
      if (provider === "google") {
        pwd = "brett"; // This will make login fail
      }

      // Just a fake logic to do a login
      if (result.username.toLowerCase() === pwd) {
        authenticationToken.set("yolo");
        // set the state of isLoggedIn to true
        mutateIsLoggedIn(true);
      }
    } catch (e) {
      console.error("error caught while contacting the login API");
      console.error(e);
    }
  });
};

export const tryLogout = async () => {
  await task(async () => {
    // clear the authenticationToken
    authenticationToken.set("");
    // set the state of isLoggedIn to false
    mutateIsLoggedIn(false);
  });
};
