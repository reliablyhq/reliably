import type { Repository } from "@/types/ui-types";

/** Remove \ and / from beginning of string */
export function removeLeadingSlash(path: string): string {
  return path.replace(/^[/\\]+/, "");
}

/** Remove \ and / from end of string */
export function removeTrailingSlash(path: string): string {
  return path.replace(/[/\\]+$/, "");
}

export function addTrailingSlash(path: string): string {
  if (!path.endsWith("/")) {
    path += "/";
  }
  return path;
}

export function shortenUuid(uuid: string): string {
  return uuid.substring(0, 7);
}

export function urlToRepository(url: string): Repository {
  const urlObject: URL = new URL(url);
  let pathname: string =
    urlObject.pathname.slice(-1) === "/"
      ? urlObject.pathname.slice(-1)
      : urlObject.pathname;
  let pathArray: string[] = pathname.split("/");
  return {
    // pathArray[0] is an empty string as pathname always starts with "/"
    organization: pathArray[1],
    repository: pathArray[2],
  };
}
