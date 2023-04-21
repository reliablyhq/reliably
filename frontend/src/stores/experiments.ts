
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type {
  Experiment,
  ExperimentScore,
  ExperimentsPage,
  SimpleExperimentsApiJsonResponse,
  ExperimentShortForm,
  AllExperimentsApiResponse,
  ExperimentImportPayload
} from "@/types/experiments";
import type { Notification } from "@/types/ui-types";

import { handleError403 } from "../utils/user";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";
import { addNotification } from "../stores/notifications";

/* c8 ignore start */
const useMockApi = import.meta.env === undefined || import.meta.env.DEV;
const baseApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api";

const apiUrlPrefix: string = useMockApi
  ? "&limit=10"
  : "";

const simpleExperimentsEndpoint: string = useMockApi
  ? "experiments_summary"
  : "experiments/summary"

const allExperimentsEndpoint: string = useMockApi
  ? "experiments_all"
  : "experiments/all";

const experimentScoreEndpoint: string = useMockApi
  ? "series-score-experiment"
  : "series/scores/experiment";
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
  const url = `${baseApiUrl}/organization/${context.value}/${simpleExperimentsEndpoint}?page=${page}${apiUrlPrefix}`;
  try {
    const response = await fetch(url);
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const e: SimpleExperimentsApiJsonResponse = await response.json();
      let data: ExperimentsPage = {
        page: page,
        experiments: e.items,
        total: e.count,
        isReady: true,
      };
      updateExperiments(data);
    }
  } catch (e) {
    const n: Notification = {
      title: "Experiments couldn't be fetched",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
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
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const e: Experiment = await response.json();
      const scoreUrl = `${baseApiUrl}/organization/${context.value}/${experimentScoreEndpoint}/${id}`
      try {
        const scoreResponse = await fetch(scoreUrl);
        if (!scoreResponse.ok) {
          throw new Error(scoreResponse.statusText);
        } else {
          const score: { score: number } = await scoreResponse.json();
          console.log(score);
          e.score = score.score;
        }
      } catch(e) {
        const n: Notification = {
          title: "Experiment score couldn't be fetched",
          message: (e as Error).message,
          type: "error",
        }
        addNotification(n);
      }
      updateExperiment(e);
    }
  } catch (e) {
    const n: Notification = {
      title: "Experiment couldn't be fetched",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};

export const deleteExperiment = async (id: string) => {
  increaseLoaderCounter();
  let success: boolean = true;
  const url = `${baseApiUrl}/organization/${context.value}/experiments/${id}`;
  try {
    const response = await fetch(url, { method: "DELETE" });
    if (response.status === 403) {
      handleError403(context.value);
    } else if (response.status === 400) {
      let r = await response.json();
      const n: Notification = {
        title: "Experiment couldn't be deleted",
        message: "This experiment is used by a plan. You must delete the plan before proceeding.",
        type: "warning",
      };
      addNotification(n);
      success = false;
    } else if (!response.ok) {
      throw new Error(response.statusText);
    }
  } catch (e) {
    const n: Notification = {
      title: "Experiment couldn't be deleted",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
    success = false;
  } finally {
    decreaseLoaderCounter();
    return success;
  }
};

export const importExperiment = async (experiment: ExperimentImportPayload, run?: boolean) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/experiments/import`;
  try {
    const response = await fetch(url,
      { method: "POST",
      headers: {
        Accept: "application/json, text/plain, */*",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(experiment),
    });
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const newExperiment: Experiment = await response.json();
      if (run === true) {
        window.location.assign(`/plans/new/?exp=${newExperiment.id}`);
      } else {
        window.location.assign(`/experiments/view/?id=${newExperiment.id}`);
      }
    }
  } catch (e) {
    const n: Notification = {
      title: "Experiment couldn't be imported",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
}

export const experimentScore = atom<ExperimentScore>({
  exp_id: null,
  score: null
});

export const updateExperimentScore = action(
  experimentScore,
  "updateExperimentScore",
  async (store, s: ExperimentScore) => {
    store.set(s);
    return store.get();
  }
);

export const fetchExperimentScore = async (id: string) => {
  increaseLoaderCounter();
  const scoreUrl = `${baseApiUrl}/organization/${context.value}/${experimentScoreEndpoint}/${id}`
  try {
    const response = await fetch(scoreUrl);
    if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const score: { score: number } = await response.json();
      updateExperimentScore({
        exp_id: id,
        score: score.score
      });
    }
  } catch(e) {
    const n: Notification = {
      title: "Experiment score couldn't be fetched",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
    updateExperimentScore({
      exp_id: null,
      score: null
    });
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
    store.set(data.items);
    return store.get();
  }
);

export const fetchAllExperiments = async () => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/${allExperimentsEndpoint}`;
  try {
    const response = await fetch(url);
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const e: AllExperimentsApiResponse = await response.json();
      updateAllExperiments(e);
    }
  } catch (e) {
    const n: Notification = {
      title: "Experiments couldn't be fetched",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};