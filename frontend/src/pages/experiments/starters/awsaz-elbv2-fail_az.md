---
name: fail_az
target: AWS AZ
category: AZ:ELBv2
type: action
module: azchaosaws.elbv2.actions
description: Simulates the loss of an AZ in an AWS Region for LBs
layout: ../../../layouts/ActivityLayout.astro
setup: |
  const default_tags = '{"Key": "AZ_FAILURE", "Value": "True"}';
---

|            |                          |
| ---------- | ------------------------ |
| **Type**   | action                   |
| **Module** | azchaosaws.elbv2.actions |
| **Name**   | fail_az                  |
| **Return** | mapping                  |

This function simulates the loss of an AZ in an AWS Region for LBs by disabling the failed az subnets in the ALB. Does not support NLBs.

**Usage**

JSON

```json
{
  "name": "fail_az",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "azchaosaws.elbv2.actions",
    "func": "fail_az",
    "arguments": {
      "az": "",
      "dry_run": true
    }
  }
}
```

YAML

```yaml
name: fail_az
provider:
  arguments:
    az: ""
    dry_run: true
  func: fail_az
  module: azchaosaws.elbv2.actions
  type: python
type: action
```

**Arguments**

| Name           | Type                 | Default            | Required |
| -------------- | -------------------- | ------------------ | -------- |
| **az**         | string               |                    | Yes      |
| **dry_run**    | bool                 |                    | Yes      |
| **tags**       | List[Dict[str, str]] | [{default_tags}]   | No       |
| **state_path** | str                  | fail_az.elbv2.json | No       |

Required:

- az (str): An availability zone
- dry_run (bool): The boolean flag to simulate a dry run or not. Setting to True will only run read-only operations and not make changes to resources. (Accepted values: True | False)

Optional:

- tags (List[Dict[str, str]]): A list of key-value pairs to filter the ELBv2(s) by. (Default: [{default_tags}])
- state_path (str): Path to generate the state data (Default: fail_az.elbv2.json). This file is used for recover_az (rollback).

**Return structure**

```json
{
  "AvailabilityZone": str,
  "DryRun": bool,
  "LoadBalancers": [
    {
      "LoadBalancerName": str,
      "Type": str,
      "Before": {
        "SubnetIds": List[str]
      },
      "After": {
        "SubnetIds": List[str]
      }
    }
  ]
}
```

**Signature**

```python
def fail_az(
    az: str = None,
    dry_run: bool = None,
    tags: List[Dict[str, str]] = [{"Key": "AZ_FAILURE", "Value": "True"}],
    state_path: str = "fail_az.{}.json".format(__package__.split(".", 1)[1]),
    configuration: Configuration = None,
) -> Dict[str, Any]:
    pass

```
