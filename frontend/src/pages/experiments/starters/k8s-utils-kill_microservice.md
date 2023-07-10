---
name: kill_microservice
target: Kubernetes
category: Utils
type: action
module: chaosk8s.utils.actions
description: Kill a microservice
layout: ../../../layouts/ActivityLayout.astro
setup: |
  const name = '{name}';
---

|            |                   |
| ---------- | ----------------- |
| **Type**   | action            |
| **Module** | chaosk8s.actions  |
| **Name**   | kill_microservice |
| **Return** | None              |

**Usage**

JSON

```json
{
  "name": "kill-microservice",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosk8s.actions",
    "func": "kill_microservice",
    "arguments": {
      "name": ""
    }
  }
}
```

YAML

```yaml
name: kill-microservice
provider:
  arguments:
    name: ""
  func: kill_microservice
  module: chaosk8s.actions
  type: python
type: action
```

**Arguments**

| Name               | Type   | Default            | Required |
| ------------------ | ------ | ------------------ | -------- |
| **name**           | string |                    | Yes      |
| **ns**             | string | "default"          | No       |
| **label_selector** | string | "name in ({name})" | No       |

Kill a microservice by `name` in the namespace `ns`.

The microservice is killed by deleting the deployment for it without a graceful period to trigger an abrupt termination.

The selected resources are matched by the given `label_selector`.

**Signature**

```python
def kill_microservice(name: str,
                      ns: str = 'default',
                      label_selector: str = 'name in ({name})',
                      secrets: Dict[str, Dict[str, str]] = None):
    pass
```
