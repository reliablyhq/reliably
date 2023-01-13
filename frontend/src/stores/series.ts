import { map, action } from "nanostores";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";
import { addNotification } from "../stores/notifications";

import type {
  SeriesContributionsForExperiments,
  SeriesExecutionsPerExperiment,
} from "@/types/series";
import type { Notification } from "@/types/ui-types";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";
const cfExpUrl: string = useMockApi
  ? "series-contributions-for-experiments"
  : "series/contributions/for/experiments";
const cfExeUrl: string = useMockApi
  ? "series-contributions-for-executions"
  : "series/contributions/for/executions";
const ExePExpUrl: string = useMockApi
  ? "series-executions-per-experiment"
  : "series/executions/per/experiment";
/* c8 ignore stop */

const context = useStore(organizationToken);

// Contributions for Experiments
export const contributionsForExperiments =
  map<SeriesContributionsForExperiments>({
    labels: [],
    datasets: [],
    state: "empty",
  });

const updateCfExp = action(
  contributionsForExperiments,
  "updateCfExp",
  async (store, data: SeriesContributionsForExperiments) => {
    store.set(data);
    return store.get();
  }
);

const fetchCfExp = async () => {
  contributionsForExperiments.setKey("state", "loading");
  const url = `${baseApiUrl}/organization/${context.value}/${cfExpUrl}`;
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
    updateCfExp(data);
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
export const loadCfExp = async () => {
  increaseLoaderCounter();
  let currentCfExp: SeriesContributionsForExperiments =
    contributionsForExperiments.get();
  /* c8 ignore start */
  // I'll find out how to test this later ;)
  if (currentCfExp.state === "loading") {
    // Do nothing.
    // All components expecting data will be updated when stats are ready
    decreaseLoaderCounter();
    return;
  }
  /* c8 ignore stop */
  try {
    await fetchCfExp();
  } finally {
    decreaseLoaderCounter();
  }
};
// End Contributions for Experiments

// Contributions for Executions
export const contributionsForExecutions =
  map<SeriesContributionsForExperiments>({
    labels: [],
    datasets: [],
    state: "empty",
  });

const updateCfExe = action(
  contributionsForExecutions,
  "updateCfExe",
  async (store, data: SeriesContributionsForExperiments) => {
    store.set(data);
    return store.get();
  }
);

const fetchCfExe = async () => {
  contributionsForExecutions.setKey("state", "loading");
  const url = `${baseApiUrl}/organization/${context.value}/${cfExeUrl}`;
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
    updateCfExe(data);
  } catch (e) {
    const n: Notification = {
      title: "Contributions couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
    contributionsForExecutions.setKey("state", "error");
  }
};

// This is the method to call from components
export const loadCfExe = async () => {
  increaseLoaderCounter();
  let currentCfExe: SeriesContributionsForExperiments =
    contributionsForExecutions.get();
  /* c8 ignore start */
  // I'll find out how to test this later ;)
  if (currentCfExe.state === "loading") {
    // Do nothing.
    // All components expecting data will be updated when stats are ready
    decreaseLoaderCounter();
    return;
  }
  /* c8 ignore stop */
  try {
    await fetchCfExe();
  } finally {
    decreaseLoaderCounter();
  }
};
// End Contributions for Executions

// Executions per Experiment
export const executionsPerExperiment = map<SeriesExecutionsPerExperiment>({
  labels: [],
  datasets: [],
  state: "empty",
});

const updateExePExp = action(
  executionsPerExperiment,
  "updateExePExp",
  async (store, data: SeriesExecutionsPerExperiment) => {
    store.set(data);
    return store.get();
  }
);

const fetchExePExp = async (id: string) => {
  executionsPerExperiment.setKey("state", "loading");
  const url = `${baseApiUrl}/organization/${context.value}/${ExePExpUrl}?exp_id=${id}`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const json: SeriesExecutionsPerExperiment = await response.json();
    console.log(json);
    let data: SeriesExecutionsPerExperiment = {
      labels: json.labels,
      datasets: json.datasets,
      state: "ready",
    };
    updateExePExp(data);
  } catch (e) {
    const n: Notification = {
      title: "Executions data couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
    executionsPerExperiment.setKey("state", "error");
  }
};

// This is the method to call from components
export const loadExePerExp = async (id: string) => {
  increaseLoaderCounter();
  let current: SeriesExecutionsPerExperiment = executionsPerExperiment.get();
  /* c8 ignore start */
  // I'll find out how to test this later ;)
  if (current.state === "loading") {
    // Do nothing.
    // All components expecting data will be updated when stats are ready
    decreaseLoaderCounter();
    return;
  }
  /* c8 ignore stop */
  try {
    await fetchExePExp(id);
  } finally {
    decreaseLoaderCounter();
  }
};
// End Contributions for Experiments
