
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type {
  Deployment,
  DeploymentsApiJsonResponse,
  DeploymentsPage,
} from "@/types/deployments";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";

const context = useStore(organizationToken);

// Deployments List
export const deployments = map<DeploymentsPage>({
  page: 0,
  deployments: [],
  total: 0,
  isReady: false,
});

export const updateDeployments = action(
  deployments,
  "updateDeployments",
  async (store, data: DeploymentsPage) => {
    store.set(data);
    return store.get();
  }
);

export const fetchDeployments = async (page: number) => {
  increaseLoaderCounter();
  const url = `https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/${context.value}/deployments?page=${page}&limit=10`;
  const response = await fetch(url);
  const e: DeploymentsApiJsonResponse = await response.json();
  let data: DeploymentsPage = {
    page: page,
    deployments: e.items,
    total: e.count,
    isReady: true,
  };
  updateDeployments(data);
  decreaseLoaderCounter();
};

export const createDeployment = async (deployment: Deployment) => {
  increaseLoaderCounter();
  const url = `https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/${context.value}/deployments`;
  try {
    const response = await fetch(url, {
      method: "POST",
      body: JSON.stringify(deployment),
    });
    if (!response.ok) {
      // TODO Better catch this error
      throw new Error(response.statusText);
    }
    const newDeployment = await response.json();
    window.location.assign(`/deployments/view?id=${newDeployment.id}`);
  } catch (e) {
    // TODO: handle error
  } finally {
    decreaseLoaderCounter();
  }
};

// Single Deployment
export const deployment = atom<Deployment | null>(null);

export const updateDeployment = action(
  deployment,
  "updateDeployment",
  async (store, e: Deployment) => {
    store.set(e);
    return store.get();
  }
);

export const fetchDeployment = async (id: string) => {
  console.log(id);
  increaseLoaderCounter();
  const url = `https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/${context.value}/deployments/${id}`;
  const response = await fetch(url);
  const e: Deployment = await response.json();
  updateDeployment(e);
  decreaseLoaderCounter();
};
