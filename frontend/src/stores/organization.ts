// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, action, map, actionFor, task } from "nanostores";
import type {
  OrganizationUser,
  OrganizationUsersPayload,
  OrganizationUsers,
} from "@/types/organization";
import type { Notification } from "@/types/ui-types";
import { useStore } from "@nanostores/vue";
import { organizationToken } from "./user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "./loader";
import { addNotification } from "./notifications";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";
/* c8 ignore stop */

const context = useStore(organizationToken);

export const users = map<OrganizationUsers>({
  users: [],
  state: "empty",
});

export const updateUsers = action(
  users,
  "updateUsers",
  async (store, data: OrganizationUsers) => {
    store.set(data);
    return store.get();
  }
);

export const fetchUsers = async () => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/users`;
  try {
    const response = await fetch(url);

    const e: OrganizationUsersPayload = await response.json();
    let data: OrganizationUsers = {
      users: e.items,
      state: "ready",
    };
    updateUsers(data);
  } catch (e) {
    const n: Notification = {
      title: "Users couldn't be fetched",
      message: (e as Error).message,
      type: "error",
    };
    addNotification(n);
    users.setKey("state", "error");
  } finally {
    decreaseLoaderCounter();
  }
};

export const removeUser = async (id: string, username: string) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/users/${id}`;
  try {
    const response = await fetch(url, { method: "DELETE" });
    if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const n: Notification = {
        title: "User was successfully removed",
        message: `${username} is not a member of your organization anymore.`,
        type: "success",
      };
      addNotification(n);
    }
  } catch (e) {
    const n: Notification = {
      title: "User couldn't be removed",
      message: (e as Error).message,
      type: "error",
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};
