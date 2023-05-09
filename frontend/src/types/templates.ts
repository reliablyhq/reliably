import type { ExperimentDefinition } from "@/types/experiments";
export interface TemplateField {
  key: string;
  title: string;
  placeholder: string;
  help: string;
  default: string;
  type: string;
  required: boolean;
}

export interface Template {
  id: string;
  created_date: string;
  metadata: {
    name: string;
    labels: string[];
  };
  spec: {
    provider: "chaostoolkit";
    type: "experiment";
    schema: {
      configuration: TemplateField[];
    };
    template: ExperimentDefinition;
  };
}

export interface TemplateCreate {
  metadata: {
    name: string;
    labels: string[];
  };
  spec: {
    provider: "chaostoolkit";
    type: "experiment";
    schema: {
      configuration: TemplateField[];
    };
    template: ExperimentDefinition;
  };
}

export interface TemplatesPage {
  page: number;
  templates: Template[];
  total: number;
  isReady: boolean;
}

export interface CatalogsApiResponse {
  items: Template[];
  count: number;
}

export interface TemplatesLabelObject {
  label: string;
  active: boolean;
}
