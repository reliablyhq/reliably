---
name: instance_count_by_health
target: AWS
category: ASG
type: probe
module: chaosaws.asg.probes
description: |
  Reports the number of instances currently in the ASG by their health status
layout: ../../../layouts/ActivityLayout.astro
---

|            |                          |
| ---------- | ------------------------ |
| **Type**   | probe                    |
| **Module** | chaosaws.asg.probes      |
| **Name**   | instance_count_by_health |
| **Return** | integer                  |

**Usage**

JSON

```json
{
  "name": "instance-count-by-health",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosaws.asg.probes",
    "func": "instance_count_by_health"
  }
}
```

YAML

```yaml
name: instance-count-by-health
provider:
  func: instance_count_by_health
  module: chaosaws.asg.probes
  type: python
type: probe
```

**Arguments**

| Name              | Type    | Default | Required |
| ----------------- | ------- | ------- | -------- |
| **asg_names**     | list    | null    | No       |
| **tags**          | list    | null    | No       |
| **count_healthy** | boolean | true    | No       |

One of:

- asg_names: a list of asg names to describe
- tags: a list of key/value pairs to collect ASG(s)

count_healthy: boolean: true for healthy instance count, false for unhealthy instance count

`tags` are expected as a list of dictionary objects:

```json
[
    {'Key': 'TagKey1', 'Value': 'TagValue1'},
    {'Key': 'TagKey2', 'Value': 'TagValue2'},
    ...
]
```

**Signature**

```python
def instance_count_by_health(asg_names: List[str] = None,
                             tags: List[Dict[str, str]] = None,
                             count_healthy: bool = True,
                             configuration: Dict[str, Dict[str, str]] = None,
                             secrets: Dict[str, Dict[str, str]] = None) -> int:
    pass

```
