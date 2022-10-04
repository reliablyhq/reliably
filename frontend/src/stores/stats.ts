import { map, action } from "nanostores";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";
import { addNotification } from "../stores/notifications";

import type { Stats, StatsApiJsonResponse } from "@/types/stats";
import type { Notification } from "@/types/ui-types";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";
/* c8 ignore stop */

const context = useStore(organizationToken);

export const stats = map<Stats>({
  experiments: null,
  executions: null,
  objectives: null,
  state: "empty",
});

const updateStats = action(stats, "updateStats", async (store, data: Stats) => {
  store.set(data);
  return store.get();
});

const fetchStats = async () => {
  stats.setKey("state", "loading");
  const url = `${baseApiUrl}/organization/${context.value}/stats`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const json: StatsApiJsonResponse = await response.json();
    let data: Stats = {
      experiments: json.experiments,
      executions: json.executions,
      objectives: json.objectives,
      state: "ready",
    };
    updateStats(data);
  } catch (e) {
    const n: Notification = {
      title: "Deployments couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
    stats.setKey("state", "error");
  }
};

// This is the method to call from components
export const loadStats = async () => {
  increaseLoaderCounter();
  let currentStats: Stats = stats.get();
  /* c8 ignore start */
  // I'll find out how to test this later ;)
  if (currentStats.state === "loading") {
    // Do nothing.
    // All components expecting data will be updated when stats are ready
    decreaseLoaderCounter();
    return;
  }
  /* c8 ignore stop */
  try {
    await fetchStats();
  } finally {
    decreaseLoaderCounter();
  }
};
