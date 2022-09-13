// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";
import type {
  Execution,
  ExecutionsApiJsonResponse,
  ExecutionsPage,
} from "@/types/executions";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "../stores/user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "../stores/loader";

const context = useStore(organizationToken);

// Executions Lists
export const executions = map<ExecutionsPage>({
  page: 0,
  executions: [],
  total: 0,
  isReady: false,
});

export const updateExecutions = action(
  executions,
  "updateExecutions",
  async (store, data: ExecutionsPage) => {
    store.set(data);
    return store.get();
  }
);

export const fetchExecutions = async (page: number, experimentId?: string) => {
  increaseLoaderCounter();
  let url = `https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/${context.value}/executions?page=${page}&limit=10&sortBy=createdAt&order=desc`;
  if (experimentId) {
    url = `https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/${context.value}/experiments/${experimentId}/executions?page=${page}&limit=10&sortBy=createdAt&order=desc`;
  }
  const response = await fetch(url);
  const e: ExecutionsApiJsonResponse = await response.json();
  let data: ExecutionsPage = {
    page: page,
    executions: e.items,
    total: e.count,
    isReady: true,
  };
  updateExecutions(data);
  decreaseLoaderCounter();
};

// Single Execution
export const execution = atom<Execution | null>(null);

export const updateExecution = action(
  execution,
  "updateExecution",
  async (store, e: Execution) => {
    store.set(e);
    return store.get();
  }
);

export const fetchExecution = async (id: string) => {
  increaseLoaderCounter();
  const url = `https://62ff903e9350a1e548e1952e.mockapi.io/api/organization/${context.value}/executions/${id}`;
  const response = await fetch(url);
  const e: Execution = await response.json();
  updateExecution(e);
  decreaseLoaderCounter();
};
