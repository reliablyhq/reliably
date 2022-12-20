export interface Plan {
  id: string;
  created_date: Date | string;
  definition: {
    environment: PlanEnvironment;
    deployment: {
      deployment_id: string;
    };
    schedule: {
      type: string;
      pattern?: string;
      via_agent?: boolean;
    };
    experiments: string[];
  };
  ref: string;
  status: string;
  error?: null | string;
}

export interface PlanCreate {
  environment: PlanEnvironment;
  deployment: {
    deployment_id: string;
  };
  schedule: {
    type: string;
    pattern?: string;
    via_agent?: boolean;
  };
  experiments: string[];
}

export interface PlanEnvironment {
  provider: string;
  name?: string;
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
