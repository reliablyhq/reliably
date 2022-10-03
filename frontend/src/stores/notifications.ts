import { atom, action, map, actionFor, task } from "nanostores";
// Since we need to use "localStorage", we need nanostores persistent
import { persistentAtom } from "@nanostores/persistent";
import { uuid } from "vue-uuid";

import type { Notification } from "@/types/ui-types";

export const notifications = atom<Notification[]>([]);

export const addNotification = action(
  notifications,
  "addNotification",
  (store, n: Notification) => {
    const notification: Notification = {
      title: n.title,
      message: n.message,
      autoClose: n.autoClose === undefined ? false : n.autoClose,
      hide: n.hide === undefined ? false : n.hide,
      createdAt: new Date(),
      id: uuid.v4(),
    };
    store.set([...store.get(), notification]);
    // return store.get();
  }
);

export const removeNotification = action(
  notifications,
  "removeNotification",
  (store, id: string) => {
    let arr: Notification[] = store.get();
    const index: number = arr.findIndex((n) => n.id === id);
    arr.splice(index, 1);
    store.set(arr);
    // return store.get();
  }
);
