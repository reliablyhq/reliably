import type { Environment } from "./environments";

export interface Integration {
  name: string;
  provider: string;
  environment: Environment;
}
