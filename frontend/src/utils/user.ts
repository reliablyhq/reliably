import { useStore } from "@nanostores/vue";
import { organizationName } from "@/stores/user";

export function handleError403(orgId: string) {
  const currentOrganizationName = useStore(organizationName);
  console.log(
    `User got a 403 error from organization ${currentOrganizationName} (${orgId})`
  );
}
