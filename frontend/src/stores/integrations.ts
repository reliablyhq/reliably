// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type { Integration } from "@/types/integrations";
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

export const createIntegration = async (integration: Integration) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/integrations`;
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        Accept: "application/json, text/plain, */*",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(integration),
    });
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const newIntegration: Integration = await response.json();
    // window.location.assign(`/environments/view/?id=${newEnvironment.id}`);
    window.location.assign("/integrations/");
  } catch (e) {
    const n: Notification = {
      title: "Integration couldn't be created",
      message: (e as Error).message,
      type: "error",
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};
