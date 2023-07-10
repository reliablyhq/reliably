---
name: cordon_node
target: Kubernetes
category: Node
type: action
module: chaosk8s.node.actions
description: |
  Cordon nodes matching the given label or name, so that no pods are scheduled on them any longer
layout: ../../../layouts/ActivityLayout.astro
---

|            |                       |
| ---------- | --------------------- |
| **Type**   | action                |
| **Module** | chaosk8s.node.actions |
| **Name**   | cordon_node           |
| **Return** | None                  |

**Usage**

JSON

```json
{
  "name": "cordon-node",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosk8s.node.actions",
    "func": "cordon_node"
  }
}
```

YAML

```yaml
name: cordon-node
provider:
  func: cordon_node
  module: chaosk8s.node.actions
  type: python
type: action
```

**Arguments**

| Name               | Type   | Default | Required |
| ------------------ | ------ | ------- | -------- |
| **name**           | string | null    | No       |
| **label_selector** | string | null    | No       |

**Signature**

```python
def cordon_node(name: str = None,
                label_selector: str = None,
                secrets: Dict[str, Dict[str, str]] = None):
    pass
```
