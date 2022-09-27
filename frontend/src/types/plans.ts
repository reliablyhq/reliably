export interface Plan {
  definition: {
    environment: PlanEnvironment;
    deployment: {
      deployment_id: string;
    };
    schedule: {
      type: string;
    };
    experiments: string[];
  };
  created_date?: Date | string;
  id?: string;
}

export interface PlanCreate {
  environment: PlanEnvironment;
  deployment: {
    deployment_id: string;
  };
  schedule: {
    type: string;
  };
  experiments: string[];
}

export interface PlanEnvironment {
  provider: string;
  name: string;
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
