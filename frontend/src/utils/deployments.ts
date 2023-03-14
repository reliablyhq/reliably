export function formatDeploymentType(t: string): string {
  if (t === "github") {
    return "[GitHub]";
  } else if (t === "reliably_cloud") {
    return "[Reliably Cloud]";
} else if (t === "reliably_cli") {
  return "[Reliably CLI]";
  } else {
    return `[${t}]`;
  }
}
