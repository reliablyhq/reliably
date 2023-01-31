import type { Environment } from "./environments";

export interface Integration {
  name: string;
  provider: string;
  environment: Environment;
  id?: string;
}

export interface IntegrationsApiJsonResponse {
  items: Integration[];
  count: number;
}

export interface IntegrationsPage {
  page: number;
  integrations: Integration[];
  total: number;
  isReady: boolean;
}
