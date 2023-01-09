// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type {
  Environment,
  EnvironmentsApiJsonResponse,
  EnvironmentsPage,
} from "@/types/environments";
import type { Notification } from "@/types/ui-types";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";
import { addNotification } from "../stores/notifications";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";

const apiUrlPrefix: string = useMockApi ? "&limit=10" : "";
/* c8 ignore stop */

const context = useStore(organizationToken);

// Environment List
export const environments = map<EnvironmentsPage>({
  page: 0,
  environments: [],
  total: 0,
  isReady: false,
});

export const updateEnvironments = action(
  environments,
  "updateEnvironments",
  async (store, data: EnvironmentsPage) => {
    store.set(data);
    return store.get();
  }
);

export const fetchEnvironments = async (page: number) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/environments?page=${page}${apiUrlPrefix}`;
  try {
    const response = await fetch(url);

    const e: EnvironmentsApiJsonResponse = await response.json();
    let data: EnvironmentsPage = {
      page: page,
      environments: e.items,
      total: e.count,
      isReady: true,
    };
    updateEnvironments(data);
  } catch (e) {
    const n: Notification = {
      title: "Environments couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};

// Single Environment
export const deleteEnvironment = async (id: string): Promise<boolean> => {
  increaseLoaderCounter();
  let success: boolean = true;
  const url = `${baseApiUrl}/organization/${context.value}/environments/${id}`;
  try {
    const response = await fetch(url, { method: "DELETE" });
    if (response.status === 400) {
      let r = await response.json();
      const n: Notification = {
        title: r.title,
        message: r.detail,
      };
      addNotification(n);
      success = false;
    } else if (!response.ok) {
      throw new Error(response.statusText);
    }
  } catch (e) {
    const n: Notification = {
      title: "Environment couldn't be deleted",
      message: (e as Error).message,
    };
    addNotification(n);
    success = false;
  } finally {
    decreaseLoaderCounter();
    return success;
  }
};
