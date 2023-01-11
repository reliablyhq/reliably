export interface Dataset {
  data: number[];
}

export interface SeriesContributionsForExperiments {
  labels: string[];
  datasets: Dataset[];
  state?: string;
}
