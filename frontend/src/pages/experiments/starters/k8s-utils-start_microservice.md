---
name: start_microservice
target: Kubernetes
category: Utils
type: action
module: chaosk8s.utils.actions
description: Start a microservice
layout: ../../layouts/ActivityLayout.astro
---

|                       |               |
| --------------------- | ------------- |
| **Type**              | action |
| **Module**            | chaosk8s.actions |
| **Name**              | start_microservice |
| **Return**              | None |

**Usage**

JSON

```json
{
  "name": "start-microservice",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosk8s.actions",
    "func": "start_microservice",
    "arguments": {
      "spec_path": ""
    }
  }
}
```

YAML

```yaml
name: start-microservice
provider:
  arguments:
    spec_path: ''
  func: start_microservice
  module: chaosk8s.actions
  type: python
type: action
```

**Arguments**

| Name | Type | Default | Required |
| --------------------- | ------------- | ------------- | ------------- |
| **spec_path**      | string |  | Yes |
| **ns**      | string | "default" | No |

The microservice is described by the deployment config, which must be the
path to the JSON or YAML representation of the deployment.

**Signature**

```python
def start_microservice(spec_path: str,
                       ns: str = 'default',
                       secrets: Dict[str, Dict[str, str]] = None):
    pass
```