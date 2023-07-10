---
name: microservice_is_not_available
target: Kubernetes
category: Utils
type: probe
module: chaosk8s.utils.probes
description: Lookup pods in the specified namespace
layout: ../../../layouts/ActivityLayout.astro
setup: |
  const name = '{name}';
---

|            |                               |
| ---------- | ----------------------------- |
| **Type**   | probe                         |
| **Module** | chaosk8s.probes               |
| **Name**   | microservice_is_not_available |
| **Return** | boolean                       |

**Usage**

JSON

```json
{
  "name": "microservice-is-not-available",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.probes",
    "func": "microservice_is_not_available",
    "arguments": {
      "name": ""
    }
  }
}
```

YAML

```yaml
name: microservice-is-not-available
provider:
  arguments:
    name: ""
  func: microservice_is_not_available
  module: chaosk8s.probes
  type: python
type: probe
```

**Arguments**

| Name               | Type   | Default            | Required |
| ------------------ | ------ | ------------------ | -------- |
| **name**           | string |                    | Yes      |
| **ns**             | string | "default"          | No       |
| **label_selector** | string | "name in ({name})" | No       |

Lookup pods with a `name` label set to the given `name` in the specified `ns`.

Raises :exc:`chaoslib.exceptions.ActivityFailed` when one of the pods with the specified `name` is in the `"Running"` phase.

**Signature**

```python
def microservice_is_not_available(
        name: str,
        ns: str = 'default',
        label_selector: str = 'name in ({name})',
        secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass
```
