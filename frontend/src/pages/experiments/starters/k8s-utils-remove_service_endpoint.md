---
name: remove_service_endpoint
target: Kubernetes
category: Utils
type: action
module: chaosk8s.utils.actions
description: Remove the service endpoint that sits in front of microservices
layout: ../../layouts/ActivityLayout.astro
---

|                       |               |
| --------------------- | ------------- |
| **Type**              | action |
| **Module**            | chaosk8s.actions |
| **Name**              | remove_service_endpoint |
| **Return**              | None |

**Usage**

JSON

```json
{
  "name": "remove-service-endpoint",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosk8s.actions",
    "func": "remove_service_endpoint",
    "arguments": {
      "name": ""
    }
  }
}
```

YAML

```yaml
name: remove-service-endpoint
provider:
  arguments:
    name: ''
  func: remove_service_endpoint
  module: chaosk8s.actions
  type: python
type: action
```

**Arguments**

| Name | Type | Default | Required |
| --------------------- | ------------- | ------------- | ------------- |
| **name**      | string |  | Yes |
| **ns**      | string | "default" | No |

**Signature**

```python
def remove_service_endpoint(name: str,
                            ns: str = 'default',
                            secrets: Dict[str, Dict[str, str]] = None):
    pass
```