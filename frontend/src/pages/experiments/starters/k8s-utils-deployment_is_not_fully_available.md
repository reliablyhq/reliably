---
name: deployment_is_not_fully_available
target: Kubernetes
category: Utils
type: probe
module: chaosk8s.utils.probes
description: |
  Wait until the deployment gets into an intermediate state where not all expected replicas are available
layout: ../../../layouts/ActivityLayout.astro
setup: |
  const name = '{name}';
---

|            |                                   |
| ---------- | --------------------------------- |
| **Type**   | probe                             |
| **Module** | chaosk8s.probes                   |
| **Name**   | deployment_is_not_fully_available |
| **Return** | None                              |

**Usage**

JSON

```json
{
  "name": "deployment-is-not-fully-available",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.probes",
    "func": "deployment_is_not_fully_available",
    "arguments": {
      "name": ""
    }
  }
}
```

YAML

```yaml
name: deployment-is-not-fully-available
provider:
  arguments:
    name: ""
  func: deployment_is_not_fully_available
  module: chaosk8s.probes
  type: python
type: probe
```

**Arguments**

| Name               | Type    | Default            | Required |
| ------------------ | ------- | ------------------ | -------- |
| **name**           | string  |                    | Yes      |
| **ns**             | string  | "default"          | No       |
| **label_selector** | string  | "name in ({name})" | No       |
| **timeout**        | integer | 30                 | No       |

Wait until the deployment gets into an intermediate state where not all
expected replicas are available. Once this state is reached, return `True`.

If the state is not reached after `timeout` seconds, an :exc:`chaoslib.exceptions.ActivityFailed` exception is raised.

**Signature**

```python
def deployment_is_not_fully_available(name: str,
                                      ns: str = 'default',
                                      label_selector: str = 'name in ({name})',
                                      timeout: int = 30,
                                      secrets: Dict[str, Dict[str,
                                                              str]] = None):
    pass
```
