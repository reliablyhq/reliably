import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";
import type { Repository, Notification } from "@/types/ui-types";
import { addNotification } from "../stores/notifications";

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
  const regexExp =
    /^[0-9a-fA-F]{8}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{12}$/gi;
  if (regexExp.test(uuid)) {
    return uuid.substring(0, 7); // First 7 characters
  } else {
    // It's not a valid UUID
    return uuid;
  }
}

export function urlToRepository(url: string): Repository {
  let repository = {
    organization: "",
    repository: "",
  };
  try {
    const urlObject: URL = new URL(url);
    let pathname: string = urlObject.pathname;
    let pathArray: string[] = pathname.split("/");
    repository.organization = pathArray[1];
    repository.repository = pathArray[2];
  } catch (e) {
    // TODO display error ?
    const n: Notification = {
      title: "This is not a valid repository URL",
      message: (e as Error).message,
    };
    addNotification(n);
  } finally {
    return repository;
  }
}

export function humanReadableTime(
  timestamp: string | Date,
  format?: string
): string {
  if (format === "short") {
    return dayjs(timestamp).format("D MMM YYYY, H:mm:ss");
  } else {
    return dayjs(timestamp).format("D MMMM YYYY, H:mm:ss");
  }
}
