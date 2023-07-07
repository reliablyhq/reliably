---
name: has_subnets
target: AWS
category: ASG
type: probe
module: chaosaws.asg.probes
description: |
  Determines if the provided autoscaling groups are in the provided subnets
layout: ../../layouts/ActivityLayout.astro
---

|                       |               |
| --------------------- | ------------- |
| **Type**              | probe |
| **Module**            | chaosaws.asg.probes |
| **Name**              | has_subnets |
| **Return**              | boolean |

**Usage**


JSON
```json
{
  "name": "has-subnets",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosaws.asg.probes",
    "func": "has_subnets",
    "arguments": {
      "subnets": []
    }
  }
}
```

YAML
```yaml
name: has-subnets
provider:
  arguments:
    subnets: []
  func: has_subnets
  module: chaosaws.asg.probes
  type: python
type: probe
```

**Arguments**

| Name | Type | Default | Required |
| --------------------- | ------------- | ------------- | ------------- |
| **subnets**      | list |  | Yes |
| **asg_names**      | list | null | No |
| **tags**      | list | null | No |

**Signature**

```python
def has_subnets(subnets: List[str],
                asg_names: List[str] = None,
                tags: List[Dict[str, str]] = None,
                configuration: Dict[str, Dict[str, str]] = None,
                secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass

```