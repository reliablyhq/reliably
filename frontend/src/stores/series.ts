import { map, action } from "nanostores";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";
import { addNotification } from "../stores/notifications";

import type { SeriesContributionsForExperiments } from "@/types/series";
import type { Notification } from "@/types/ui-types";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";
const cfeUrl: string = useMockApi
  ? "series-contributions-for-experiments"
  : "series/contributions/for/experiments";
/* c8 ignore stop */

const context = useStore(organizationToken);

export const contributionsForExperiments =
  map<SeriesContributionsForExperiments>({
    labels: [],
    datasets: [],
    state: "empty",
  });

const updateCfe = action(
  contributionsForExperiments,
  "updateCfe",
  async (store, data: SeriesContributionsForExperiments) => {
    store.set(data);
    return store.get();
  }
);

const fetchCfe = async () => {
  contributionsForExperiments.setKey("state", "loading");
  const url = `${baseApiUrl}/organization/${context.value}/${cfeUrl}`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const json: SeriesContributionsForExperiments = await response.json();
    console.log(json);
    let data: SeriesContributionsForExperiments = {
      labels: json.labels,
      datasets: json.datasets,
      state: "ready",
    };
    updateCfe(data);
  } catch (e) {
    const n: Notification = {
      title: "Contributions couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
    contributionsForExperiments.setKey("state", "error");
  }
};

// This is the method to call from components
export const loadCfe = async () => {
  increaseLoaderCounter();
  let currentCfe: SeriesContributionsForExperiments =
    contributionsForExperiments.get();
  /* c8 ignore start */
  // I'll find out how to test this later ;)
  if (currentCfe.state === "loading") {
    // Do nothing.
    // All components expecting data will be updated when stats are ready
    decreaseLoaderCounter();
    return;
  }
  /* c8 ignore stop */
  try {
    await fetchCfe();
  } finally {
    decreaseLoaderCounter();
  }
};
