---
name: all_microservices_healthy
target: Kubernetes
category: Utils
type: probe
module: chaosk8s.utils.probes
description: Check all microservices in the system are running and available
layout: ../../../layouts/ActivityLayout.astro
---

|            |                                       |
| ---------- | ------------------------------------- |
| **Type**   | probe                                 |
| **Module** | chaosk8s.probes                       |
| **Name**   | all_microservices_healthy             |
| **Return** | Tuple[Dict[str, Any], Dict[str, Any]] |

**Usage**

JSON

```json
{
  "name": "all-microservices-healthy",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.probes",
    "func": "all_microservices_healthy"
  }
}
```

YAML

```yaml
name: all-microservices-healthy
provider:
  func: all_microservices_healthy
  module: chaosk8s.probes
  type: python
type: probe
```

**Arguments**

| Name   | Type   | Default   | Required |
| ------ | ------ | --------- | -------- |
| **ns** | string | "default" | No       |

Raises :exc:`chaoslib.exceptions.ActivityFailed` when the state is not as expected.

**Signature**

```python
def all_microservices_healthy(
    ns: str = 'default',
    secrets: Dict[str, Dict[str, str]] = None
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    pass
```
