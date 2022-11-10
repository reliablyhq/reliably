import type { ExperimentDefinition } from "@/types/experiments";

export function isExperiment(object: Object): object is ExperimentDefinition {
  return (
    checkTitle(object) &&
    checkDescription(object) &&
    checkContributions(object) &&
    checkTags(object)
  );
}

// There must be a title, and it must be a string
function checkTitle(object: Object): boolean {
  if (object.hasOwnProperty.call(object, "title")) {
    return typeof (object as ExperimentDefinition).title === "string";
  }
  return false;
}

// If there is a description, it must be a string
function checkDescription(object: Object): boolean {
  if (object.hasOwnProperty.call(object, "description")) {
    return typeof (object as ExperimentDefinition).title === "string";
  }
  return true;
}

// If there is a contributions object, it must be a string
function checkContributions(object: Object): boolean {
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

// If there are tags, it must be a string array
function checkTags(object: Object): boolean {
  if (object.hasOwnProperty.call(object, "tags")) {
    (object as ExperimentDefinition).tags!.forEach((tag) => {
      if (typeof tag !== "string") {
        return false;
      }
    });
  }
  return true;
}
