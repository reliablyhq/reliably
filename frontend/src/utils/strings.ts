/** Remove \ and / from beginning of string */
export function removeLeadingSlash(path: string) {
  return path.replace(/^[/\\]+/, "");
}

/** Remove \ and / from end of string */
export function removeTrailingSlash(path: string) {
  return path.replace(/[/\\]+$/, "");
}

export function addTrailingSlash(path: string) {
  if (!path.endsWith("/")) {
    path += "/";
  }
  return path;
}

export function shortenUuid(uuid: string) {
  return uuid.substring(0, 7);
}
