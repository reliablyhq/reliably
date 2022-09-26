
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, action, map, actionFor, task } from "nanostores";
// Since we need to use "localStorage", we need nanostores persistent
import { persistentAtom } from "@nanostores/persistent";
import type { User, UserApiJson, UserProfile, Token } from "@/types/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";

const profileEndpoint: string = useMockApi
  ? "1/info/1"
  : "info";

const tokensEndpoint: string = useMockApi
  ? "1/tokens"
  : "tokens";

const createTokenEndpoint: string = useMockApi
  ? "1/createToken"
  : "tokens";
/* c8 ignore stop */

export const isLoggedIn = atom<boolean>(false);
export const organizationToken = persistentAtom<string>("reliably:context", "");
export const user = persistentAtom<User>(
  "reliably:user",
  {
    profile: {
      email: "",
      username: "",
      id: "",
      picture: "",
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

export const mutateContext = action(
  organizationToken,
  "mutateContext",
  (store, newContext: string) => {
    store.set(newContext);
    return store.get();
  }
)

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
      id: "",
      picture: "",
    },
    orgs: [],
  });
  await task(async () => {
    try {
      const response = await fetch(`${baseApiUrl}/me/${profileEndpoint}`);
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

      const userJson: UserApiJson = await response.json();
      organizationToken.set(context);
      let p: UserProfile = {
        id: userJson.profile.id,
        username: userJson.profile.username,
        email: userJson.profile.email,
        picture: userJson.openid_profile.picture,
      };
      let u: User = {
        profile: p,
        orgs: userJson.orgs
      };
      user.set(u);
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
        id: "",
        picture: "",
      },
      orgs: [],
    });
    // set the state of isLoggedIn to false
    mutateIsLoggedIn(false);
  });
};

export const createToken = async (tokenName: string): Promise<void | Token> => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/me/${createTokenEndpoint}`;
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        'Accept': 'application/json, text/plain, */*',
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({name: tokenName}),
    });
    if (!response.ok) {
      // TODO Better catch this error
      throw new Error(response.statusText);
    }
    const newToken: Token = await response.json();
    return newToken;
  } catch (e) {
    // TODO: handle error
    // error 409: name already exists
  } finally {
    decreaseLoaderCounter();
  }
}
