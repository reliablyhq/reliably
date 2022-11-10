import type {
  ExperimentDefinition,
  ContributionTypes,
} from "@/types/experiments";

export function isExperiment(object: Object): object is ExperimentDefinition {
  return hasTitle(object) && hasDescription(object) && hasContributions(object);
}

// There must be a title, and it must be a string
function hasTitle(object: Object): boolean {
  if (object.hasOwnProperty.call(object, "title")) {
    return typeof (object as ExperimentDefinition).title === "string";
  }
  return false;
}

// If there is a description, it must be a string
function hasDescription(object: Object): boolean {
  if (object.hasOwnProperty.call(object, "description")) {
    return typeof (object as ExperimentDefinition).title === "string";
  }
  return true;
}

// If there is a contributions object, it must be a string
function hasContributions(object: Object): boolean {
  const validContributions: string[] = ["none", "low", "medium", "high"];
  if (object.hasOwnProperty.call(object, "contributions")) {
    let contributions = (object as ExperimentDefinition).contributions;
    if (contributions !== undefined) {
      let contributionsAreValid: boolean = true;
      for (const [key, value] of Object.entries(contributions!)) {
        contributionsAreValid = validContributions.includes(value);
      }
      return contributionsAreValid;
    }
  }
  return true;
}
