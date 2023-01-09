export interface Environment {
  name: string;
  envvars: Var[];
  secrets: (EnvSecret | PathSecret)[];
  id: string;
  org_id: string;
  created_date: string;
}

interface Var {
  var_name: string;
  value: string;
}
interface EnvSecret {
  var_name: string;
  value: string;
  key: string;
}

interface PathSecret {
  path: string;
  value: string;
  key: string;
}

export interface EnvironmentsApiJsonResponse {
  items: Environment[];
  count: number;
}

export interface EnvironmentsPage {
  page: number;
  environments: Environment[];
  total: number;
  isReady: boolean;
}
