export function formatDeploymentType(t: string): string {
  if (t === "github") {
    return "[GitHub]";
  } else if (t === "reliably_cloud") {
    return "[Reliably]";
  } else {
    return `[${t}]`;
  }
}
