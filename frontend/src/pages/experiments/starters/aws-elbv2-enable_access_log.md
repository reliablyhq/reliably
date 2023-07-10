---
name: enable_access_log
target: AWS
category: ELBv2
type: action
module: chaosaws.elbv2.actions
description: Enable or disable access logs of ELB
layout: ../../../layouts/ActivityLayout.astro
---

|            |                        |
| ---------- | ---------------------- |
| **Type**   | action                 |
| **Module** | chaosaws.elbv2.actions |
| **Name**   | enable_access_log      |
| **Return** | boolean                |

**Usage**

JSON

```json
{
  "name": "enable-access-log",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosaws.elbv2.actions",
    "func": "enable_access_log",
    "arguments": {
      "load_balancer_arn": ""
    }
  }
}
```

YAML

```yaml
name: enable-access-log
provider:
  arguments:
    load_balancer_arn: ""
  func: enable_access_log
  module: chaosaws.elbv2.actions
  type: python
type: action
```

**Arguments**

| Name                  | Type    | Default | Required |
| --------------------- | ------- | ------- | -------- |
| **load_balancer_arn** | string  |         | Yes      |
| **enable**            | boolean | false   | No       |
| **bucket_name**       | string  | null    | No       |

**Signature**

```python
def enable_access_log(load_balancer_arn: str,
                      enable: bool = False,
                      bucket_name: str = None,
                      configuration: Dict[str, Dict[str, str]] = None,
                      secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass

```
