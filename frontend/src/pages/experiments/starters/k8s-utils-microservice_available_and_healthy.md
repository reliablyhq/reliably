---
name: microservice_available_and_healthy
target: Kubernetes
category: Utils
type: probe
module: chaosk8s.utils.probes
description: Lookup a deployment by `name` in the namespace `ns`
layout: ../../../layouts/ActivityLayout.astro
---

|            |                                    |
| ---------- | ---------------------------------- |
| **Type**   | probe                              |
| **Module** | chaosk8s.probes                    |
| **Name**   | microservice_available_and_healthy |
| **Return** | Union[bool, NoneType]              |

**Usage**

JSON

```json
{
  "name": "microservice-available-and-healthy",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.probes",
    "func": "microservice_available_and_healthy",
    "arguments": {
      "name": ""
    }
  }
}
```

YAML

```yaml
name: microservice-available-and-healthy
provider:
  arguments:
    name: ""
  func: microservice_available_and_healthy
  module: chaosk8s.probes
  type: python
type: probe
```

**Arguments**

| Name               | Type   | Default   | Required |
| ------------------ | ------ | --------- | -------- |
| **name**           | string |           | Yes      |
| **ns**             | string | "default" | No       |
| **label_selector** | string | null      | No       |

The selected resources are matched by the given `label_selector`.

Raises :exc:`chaoslib.exceptions.ActivityFailed` when the state is not
as expected.

**Signature**

```python
def microservice_available_and_healthy(
        name: str,
        ns: str = 'default',
        label_selector: str = None,
        secrets: Dict[str, Dict[str, str]] = None) -> Union[bool, NoneType]:
    pass
```
