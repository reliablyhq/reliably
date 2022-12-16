import { atom, action, onMount, onStop } from "nanostores";

export const counter = atom(0);

export const increaseLoaderCounter = action(
  counter,
  "increaseLoaderCounter",
  (store) => {
    store.set(store.get() + 1);
    // return store.get();
  }
);

export const decreaseLoaderCounter = action(
  counter,
  "decreaseLoaderCounter",
  (store) => {
    store.set(store.get() - 1);
    // return store.get();
  }
);
