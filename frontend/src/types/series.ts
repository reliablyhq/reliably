export interface SeriesContributionsForExperimentsDataset {
  data: number[];
}

export interface SeriesContributionsForExperiments {
  labels: string[];
  datasets: SeriesContributionsForExperimentsDataset[];
  state?: string;
}

export interface SeriesExecutionsPerExperimentDataset {
  name: string;
  data: number[];
  kind?: string;
  loc?: string;
  stack: string;
}

export interface SeriesExecutionsPerExperiment {
  labels: string[];
  datasets: SeriesExecutionsPerExperimentDataset[];
  state?: string;
}
