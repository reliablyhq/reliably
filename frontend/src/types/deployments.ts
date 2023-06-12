export interface Deployment {
  name: string;
  definition:
    | GitHubDeploymentDefinition
    | ReliablyDeploymentDefinition
    | ContainerDeploymentDefinition;
  id?: string;
  org_id?: string;
  created_date?: Date | string;
}

export interface DeploymentsApiJsonResponse {
  items: Deployment[];
  count: number;
}

export interface DeploymentsPage {
  page: number;
  deployments: Deployment[];
  total: number;
  isReady: boolean;
}

export interface DeploymentForPlanForm {
  name: string;
  id: string;
  type: string;
}

export interface GitHubDeploymentDefinition {
  type: string;
  repo: string;
  branch?: string;
  name?: string;
  username: string;
  token: string;
}

interface ReliablyDeploymentDefinition {
  type: string;
}

export interface ContainerDeploymentDefinition {
  type: string;
  image: string;
}
