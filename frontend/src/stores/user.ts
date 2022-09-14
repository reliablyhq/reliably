
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, action, map, actionFor, task } from "nanostores";
// Since we need to use "localStorage", we need nanostores persistent
import { persistentAtom } from "@nanostores/persistent";
import type { User } from "@/types/user";

export const isLoggedIn = atom<boolean>(false);
export const organizationToken = persistentAtom<string>("reliably:context", "");
export const user = persistentAtom<User>(
  "reliably:user",
  {
    profile: {
      email: "",
      username: "",
    },
    orgs: [],
  },
  {
    encode: JSON.stringify,
    decode: JSON.parse,
  }
);

export const mutateIsLoggedIn = action(
  isLoggedIn,
  "mutateIsLoggedIn",
  (store, isLoggedIn: boolean) => {
    store.set(isLoggedIn);
    return store.get();
  }
);

export const updateUserEmail = action(
  user,
  "updateUserEmail",
  async (store, newEmail: string) => {
    // TODO update in backend
    const currentUser: User = user.get();
    currentUser.profile.email = newEmail;
    store.set(currentUser);
  }
);

export const tryLogin = async (context: string) => {
  user.set({
    profile: {
      username: "",
      email: "",
    },
    orgs: [],
  });
  await task(async () => {
    try {
      const response = await fetch(
        "https://62ff903e9350a1e548e1952e.mockapi.io/api/me/1/info"
      );
      if (!response.ok) {
        /* c8 ignore start */
        if (response.status === 401) {
          window.location.replace("/login");
        } else {
          /* c8 ignore stop */
          // TODO Better catch this error
          // throw new Error(response.statusText);
        }
      }

      const userJson: User = await response.json();
      organizationToken.set(context);
      user.set(userJson);
      mutateIsLoggedIn(true);
    } catch (e) {
      // TODO Handle this
      // error caught while contacting the login API;
      // console.error(e);
    }
  });
};

export const tryLogout = async () => {
  await task(async () => {
    // clear the organizationToken and user
    organizationToken.set("");
    user.set({
      profile: {
        username: "",
        email: "",
      },
      orgs: [],
    });
    // set the state of isLoggedIn to false
    mutateIsLoggedIn(false);
  });
};
