
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type {
  Experiment,
  ExperimentsApiJsonResponse,
  ExperimentsPage,
  ExperimentShortForm,
  AllExperimentsApiResponse
} from "@/types/experiments";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";

const apiUrlPrefix: string = useMockApi
  ? "&limit=10&sortBy=extensions[0].lastExecution&order=desc"
  : "";

  const allExpsEndpoint: string = useMockApi
  ? "1/all"
  : "all";
/* c8 ignore stop */

const context = useStore(organizationToken);

// Experiments List
export const experiments = map<ExperimentsPage>({
  page: 0,
  experiments: [],
  total: 0,
  isReady: false,
});

export const updateExperiments = action(
  experiments,
  "updateExperiments",
  async (store, data: ExperimentsPage) => {
    store.set(data);
    return store.get();
  }
);

export const fetchExperiments = async (page: number) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/experiments?page=${page}${apiUrlPrefix}`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const e: ExperimentsApiJsonResponse = await response.json();
    let data: ExperimentsPage = {
      page: page,
      experiments: e.items,
      total: e.count,
      isReady: true,
    };
    updateExperiments(data);
  } catch (e) {
    // TODO send notification
  } finally {
    decreaseLoaderCounter();
  }
};

// Single Experiment
export const experiment = atom<Experiment | null>(null);

export const updateExperiment = action(
  experiment,
  "updateExperiment",
  async (store, e: Experiment) => {
    store.set(e);
    return store.get();
  }
);

export const fetchExperiment = async (id: string) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/experiments/${id}`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const e: Experiment = await response.json();
    updateExperiment(e);
  } catch (e) {
    // TODO catch error
  } finally {
    decreaseLoaderCounter();
  }
};

// All Experiments (in short form)
// Experiments List
export const allExperiments = atom<ExperimentShortForm[]>([]);

export const updateAllExperiments = action(
  allExperiments,
  "updateExperiments",
  async (store, data: AllExperimentsApiResponse) => {
    console.log("data");
    store.set(data.items);
    console.log(store.get());
    return store.get();
  }
);

export const fetchAllExperiments = async () => {
  increaseLoaderCounter();
  console.log("fetchAllExperiments");
  const url = `${baseApiUrl}/organization/${context.value}/experiments/${allExpsEndpoint}`;
  console.log(url);
  try {
    const response = await fetch(url);
    console.log(response);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const e: AllExperimentsApiResponse = await response.json();
    console.log(e);
    updateAllExperiments(e);
  } catch (e) {
    // TODO send notification
    console.log("something went wrong");
  } finally {
    decreaseLoaderCounter();
  }
};