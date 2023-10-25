import type { Activity, TemplateActivity } from "@/types/ui-types";

export function getActivityMeta(activity: TemplateActivity): Activity {
  const metadata = activity.template.manifest.metadata;
  const template = activity.template.manifest.spec.template;

  const id = metadata.name;
  const name = metadata.name;
  const target = metadata.labels[0];
  const category = metadata.labels[metadata.labels.length - 1];
  let type = "";
  const description = template.title;
  let module = "";

  if (template.method && template.method.length) {
    type = template.method[0].type;
  } else if (
    template["steady-state-hypothesis"] &&
    template["steady-state-hypothesis"].probes &&
    template["steady-state-hypothesis"].probes.length
  ) {
    type = template["steady-state-hypothesis"].probes[0].type;
  } else if (template.rollbacks && template.rollbacks.length) {
    type = template.rollbacks[0].type;
  }
  module = type;

  return {
    id: id,
    name: name,
    target: target,
    category: category,
    type: type,
    description: description,
    module: module,
  };
}
