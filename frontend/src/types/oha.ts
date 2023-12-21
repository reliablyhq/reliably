export interface OhaSummary {
  total: number;
  average: number;
  fastest: number;
  slowest: number;
  totalData: number;
  sizePerSec: number;
  successRate: number;
  requestsPerSec: number;
  sizePerRequest: number;
}

export interface OhaResponseTimeHistogram {
  [key: string]: number;
}

export interface OhaOutput {
  summary: OhaSummary;
  responseTimeHistogram: OhaResponseTimeHistogram;
  responseTimeHistogramSuccessful: OhaResponseTimeHistogram;
  responseTimeHistogramNotSuccessful: OhaResponseTimeHistogram;
}
