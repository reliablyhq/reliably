
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type {
  Plan,
  PlanCreate,
  PlansApiJsonResponse,
  PlansPage,
} from "@/types/plans";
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

const experimentsPlanApiUrl: string = useMockApi
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : "/api/v1";

const apiUrlPrefix: string = useMockApi ? "&limit=10" : "";
/* c8 ignore stop */

const context = useStore(organizationToken);

// Plans List
export const plans = map<PlansPage>({
  page: 0,
  plans: [],
  total: 0,
  isReady: false,
});

export const updatePlans = action(
  plans,
  "updatePlans",
  async (store, data: PlansPage) => {
    store.set(data);
    return store.get();
  }
);

export const fetchPlans = async (page: number) => {
  increaseLoaderCounter();
  // TODO try / catch
  const url = `${baseApiUrl}/organization/${context.value}/plans?page=${page}${apiUrlPrefix}`;
  const response = await fetch(url);
  const p: PlansApiJsonResponse = await response.json();
  let data: PlansPage = {
    page: page,
    plans: p.items,
    total: p.count,
    isReady: true,
  };
  updatePlans(data);
  decreaseLoaderCounter();
};

// When getting the list of plans using an experiment
export const plansIds = atom<string[]>([]);

export const updatePlansIds = action(
  plansIds,
  "updatePlanIds",
  async (store, data: string[]) => {
    store.set(data);
    return store.get();
  }
);

export const fetchExperimentPlans = async (expId: string) => {
  increaseLoaderCounter();
  const url = `${experimentsPlanApiUrl}/v1/organization/${context.value}/experiments/${expId}/plans`;
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const data: string[] = await response.json();
    updatePlansIds(data);
  } catch (e) {
    const n: Notification = {
      title: "Plans couldn't be fetched",
      message: (e as Error).message,
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
}

export const createPlan = async (plan: PlanCreate) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/plans`;
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        Accept: "application/json, text/plain, */*",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(plan),
    });
    if (!response.ok) {
      throw new Error(response.statusText);
    }
    const newPlan: Plan = await response.json();
    window.location.assign(`/plans/view?id=${newPlan.id}`);
  } catch (e) {
    const n: Notification = {
      title: "Plan couldn't be created",
      message: (e as Error).message,
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};

export const deletePlan = async (id: string) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/plans/${id}`;
  try {
    const response = await fetch(url, { method: "DELETE" });
    if (!response.ok) {
      throw new Error(response.statusText);
    }
  } catch (e) {
    const n: Notification = {
      title: "Plan couldn't be deleted",
      message: (e as Error).message,
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};

// Single Plan
export const plan = atom<Plan | null>(null);

export const updatePlan = action(plan, "updatePlan", async (store, p: Plan) => {
  store.set(p);
  return store.get();
});

export const fetchPlan = async (id: string) => {
  // TODO try / catch
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/plans/${id}`;
  const response = await fetch(url);
  const newPlan: Plan = await response.json();
  updatePlan(newPlan);
  decreaseLoaderCounter();
};
