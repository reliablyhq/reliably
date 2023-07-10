---
name: create_toxic
target: ToxiProxy
category: Proxy
type: action
module: chaostoxi.toxic.actions
description: Create any of the supported types of toxics with their attributes
layout: ../../../layouts/ActivityLayout.astro
---

|            |                         |
| ---------- | ----------------------- |
| **Type**   | action                  |
| **Module** | chaostoxi.toxic.actions |
| **Name**   | create_toxic            |
| **Return** | boolean                 |

**Usage**

JSON

```json
{
  "name": "create-toxic",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaostoxi.toxic.actions",
    "func": "create_toxic",
    "arguments": {
      "for_proxy": "",
      "toxic_name": "",
      "toxic_type": ""
    }
  }
}
```

YAML

```yaml
name: create-toxic
provider:
  arguments:
    for_proxy: ""
    toxic_name: ""
    toxic_type: ""
  func: create_toxic
  module: chaostoxi.toxic.actions
  type: python
type: action
```

**Arguments**

| Name           | Type    | Default      | Required |
| -------------- | ------- | ------------ | -------- |
| **for_proxy**  | string  |              | Yes      |
| **toxic_name** | string  |              | Yes      |
| **toxic_type** | string  |              | Yes      |
| **stream**     | string  | "downstream" | No       |
| **toxicity**   | number  | 1.0          | No       |
| **attributes** | mapping | null         | No       |

**Signature**

```python
def create_toxic(for_proxy: str,
                 toxic_name: str,
                 toxic_type: str,
                 stream: str = 'downstream',
                 toxicity: float = 1.0,
                 attributes: Dict[str, Any] = None,
                 configuration: Dict[str, Dict[str, str]] = None) -> bool:
    pass
```
