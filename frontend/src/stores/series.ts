import { map, action } from "nanostores";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";
import { addNotification } from "../stores/notifications";
import { contributionToNumber } from "@/utils/contributions";

import type {
  SeriesContributionsForExperiments,
  SeriesContributionsForExperimentsDataset,
  SeriesContributionsForExecutionsPayload,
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
export const contributionsForRadar = map<SeriesContributionsForExperiments>({
  labels: [],
  datasets: [],
  state: "empty",
});

// Old payload
// {
//   "organizationId": "1",
//   "labels": [
//     "quality",
//     "security",
//     "performance",
//     "availability"
//   ],
//   "datasets": [
//     {
//       "data": [
//         54,
//         72,
//         13,
//         1
//       ]
//     }
//   ]
// }

const updateContributionsForRadar = action(
  contributionsForRadar,
  "updateContributionsForRadar",
  async (store, data: SeriesContributionsForExperiments) => {
    store.set(data);
    return store.get();
  }
);

function setContributionsForRadar(
  json: SeriesContributionsForExecutionsPayload
) {
  let labels: string[] = [];
  let numbers: number[] = [];
  for (const [key, value] of Object.entries(json.experiments)) {
    const c = json.experiments[key].c;
    const x = json.experiments[key].x;
    for (const [key, value] of Object.entries(c)) {
      let indexToUpdate: number = -1;
      const index = labels.findIndex((e) => e === key);
      if (index !== -1) {
        indexToUpdate = index;
      } else {
        labels.push(key);
        numbers.push(0);
        indexToUpdate = labels.length - 1;
      }
      const base = contributionToNumber(value);
      let score = 0;
      if (base !== null) {
        score = base * x.length;
      }
      numbers[indexToUpdate] = numbers[indexToUpdate] + score;
    }
  }
  let data: SeriesContributionsForExperiments = {
    labels: labels,
    datasets: [
      {
        data: [...numbers],
      },
    ],
    state: "ready",
  };
  updateContributionsForRadar(data);
}

const fetchCfExe = async () => {
  contributionsForRadar.setKey("state", "loading");
  const url = `${baseApiUrl}/organization/${context.value}/${cfExeUrl}`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const json: SeriesContributionsForExecutionsPayload = await response.json();
    setContributionsForRadar(json);
  } catch (e) {
    const n: Notification = {
      title: "Contributions couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
    contributionsForRadar.setKey("state", "error");
  }
};

// This is the method to call from components
export const loadContributionsForRadar = async () => {
  increaseLoaderCounter();
  let currentContributions: SeriesContributionsForExperiments =
    contributionsForRadar.get();
  /* c8 ignore start */
  // I'll find out how to test this later ;)
  if (currentContributions.state === "loading") {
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
