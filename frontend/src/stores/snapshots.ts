
// Do not remove the (empty) line above it helps with code coverage in c8
import { atom, map, action } from "nanostores";

import type {
  NewSnapshot,
  Snapshot,
  SnapshotSummary,
  SnapshotsPage,
  SnapshotsApiJsonResponse,
  SnapshotsSummaryApiJsonResponse,
} from "@/types/snapshots";
import type { Notification } from "@/types/ui-types";

import { handleError403 } from "../utils/user";
import { getReliablyUiExtension } from "../utils/experiments";

import { useStore } from "@nanostores/vue";
import { organizationToken } from "./user";
import { increaseLoaderCounter, decreaseLoaderCounter } from "./loader";
import { addNotification } from "./notifications";

/* c8 ignore start */
const baseApiUrl: string = import.meta.env === undefined
  ? "https://62ff903e9350a1e548e1952e.mockapi.io/api"
  : import.meta.env.PUBLIC_API_URL;
const useMockApi = 
  baseApiUrl === "https://62ff903e9350a1e548e1952e.mockapi.io/api";

const apiUrlPrefix: string = useMockApi
  ? "&limit=10"
  : "";

const snapshotsSummaryEndpoint: string = useMockApi
  ? "snapshots_summary"
  : "snapshots/summary"

const allSnapshotsEndpoint: string = useMockApi
  ? "snapshots_all"
  : "snapshots/all";

/* c8 ignore stop */

const context = useStore(organizationToken);

// Snapshots List
export const snapshots = map<SnapshotsPage>({
  page: 0,
  total: 0,
  isReady: false,
});

export const updateSnapshots = action(
  snapshots,
  "updateSnapshots",
  async (store, data: SnapshotsPage) => {
    store.set(data);
    return store.get();
  }
);

export const fetchSnapshots = async (page: number, term?: string) => {
  increaseLoaderCounter();
  let url = `${baseApiUrl}/organization/${context.value}/${snapshotsSummaryEndpoint}?page=${page}${apiUrlPrefix}`;

  if (term) {
    url = `${baseApiUrl}/organization/${context.value}/${snapshotsSummaryEndpoint}?pattern=${term}&page=${page}${apiUrlPrefix}`;
  }

  try {
    const response = await fetch(url);
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const e: SnapshotsSummaryApiJsonResponse = await response.json();
      let data: SnapshotsPage = {
        page: page,
        total: e.count,
        isReady: true,
      };
      updateSnapshots(data);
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

// Single Snapshot
export const snapshot = atom<Snapshot | null>(null);

export const updateSnapshot = action(
  snapshot,
  "updateSnapshot",
  async (store, e: Snapshot) => {
    store.set(e);
    return store.get();
  }
);

export const fetchSnapshot = async (id: string) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/snapshots/${id}`;
  try {
    const response = await fetch(url);
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const e: Snapshot = await response.json();
      updateSnapshot(e);
    }
  } catch (e) {
    const n: Notification = {
      title: "Snapshot couldn't be fetched",
      message: (e as Error).message,
      type: "error",
    }
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};

export const deleteSnapshot = async (id: string) => {
  increaseLoaderCounter();
  let success: boolean = true;
  const url = `${baseApiUrl}/organization/${context.value}/snapshots/${id}`;
  try {
    const response = await fetch(url, { method: "DELETE" });
    if (response.status === 403) {
      handleError403(context.value);
    } else if (response.status === 400) {
      let r = await response.json();
      const n: Notification = {
        title: "Snapshot couldn't be deleted",
        message: "This snapshot is used by a plan. You must delete the plan before proceeding.",
        type: "warning",
      };
      addNotification(n);
      success = false;
    } else if (!response.ok) {
      throw new Error(response.statusText);
    }
  } catch (e) {
    const n: Notification = {
      title: "Snapshot couldn't be deleted",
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

export const createSnapshot = async (snapshot: NewSnapshot) => {
  increaseLoaderCounter();
  const url = `${baseApiUrl}/organization/${context.value}/snapshots`;
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        Accept: "application/json, text/plain, */*",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(snapshot),
    });
    if (response.status === 403) {
      handleError403(context.value);
    } else if (!response.ok) {
      throw new Error(response.statusText);
    } else {
      const newSnapshot: Snapshot = await response.json();
      window.location.assign(`/snapshots/view/?id=${newSnapshot.id}`);
    }
  } catch (e) {
    const n: Notification = {
      title: "Snapshot couldn't be generated",
      message: (e as Error).message,
      type: "error",
    };
    addNotification(n);
  } finally {
    decreaseLoaderCounter();
  }
};
