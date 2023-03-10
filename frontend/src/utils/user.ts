import { useStore } from "@nanostores/vue";
import { organizationName } from "../stores/user";

export function handleError403(orgId: string) {
  const currentOrganizationName = useStore(organizationName);
  let displayedName: string =
    currentOrganizationName.value === ""
      ? "[unknown]"
      : currentOrganizationName.value;
  console.log(
    `User got a 403 error from organization ${displayedName} (id: ${orgId})`
  );
}
