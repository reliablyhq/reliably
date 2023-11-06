import { atom, action } from "nanostores";

import type { Configuration } from "@/types/experiments";

export const configurationHolder = atom<Configuration | null>(null);

export const updateConfigurationHolder = action(
  configurationHolder,
  "updateConfigurationHolder",
  async (store, data: Configuration | null) => {
    store.set(data);
    return store.get();
  }
);
