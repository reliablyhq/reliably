import type { integrations } from "@/stores/integrations";

export interface Plan {
  id: string;
  created_date: Date | string;
  definition: {
    environment: PlanGitHubEnvironment | PlanReliablyEnvironment | null;
    deployment: {
      deployment_id: string;
    };
    schedule: {
      type: string;
      pattern?: string;
      via_agent?: boolean;
    };
    integrations?: string[];
    experiments: string[];
  };
  ref: string;
  status: string;
  error?: null | string;
}

export interface PlanCreate {
  environment: PlanGitHubEnvironment | PlanReliablyEnvironment | null;
  deployment: {
    deployment_id: string;
  };
  schedule: {
    type: string;
    pattern?: string;
    via_agent?: boolean;
  };
  experiments: string[];
  integrations: string[];
}

export interface PlanGitHubEnvironment {
  provider: "github";
  name?: string;
}

export interface PlanReliablyEnvironment {
  provider: "reliably_cloud";
  id?: string;
}

export interface PlansApiJsonResponse {
  items: Plan[];
  count: number;
}

export interface PlansPage {
  page: number;
  plans: Plan[];
  total: number;
  isReady: boolean;
}
