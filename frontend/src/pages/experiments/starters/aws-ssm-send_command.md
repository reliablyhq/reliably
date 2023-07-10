---
name: send_command
target: AWS
category: SSM
type: action
module: chaosaws.ssm.actions
description: Runs commands on one or more managed instances
layout: ../../../layouts/ActivityLayout.astro
---

|            |                      |
| ---------- | -------------------- |
| **Type**   | action               |
| **Module** | chaosaws.ssm.actions |
| **Name**   | send_command         |
| **Return** | mapping              |

**Usage**

JSON

```json
{
  "name": "send-command",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosaws.ssm.actions",
    "func": "send_command",
    "arguments": {
      "document_name": ""
    }
  }
}
```

YAML

```yaml
name: send-command
provider:
  arguments:
    document_name: ""
  func: send_command
  module: chaosaws.ssm.actions
  type: python
type: action
```

**Arguments**

| Name                 | Type    | Default | Required |
| -------------------- | ------- | ------- | -------- |
| **document_name**    | string  |         | Yes      |
| **targets**          | list    | null    | No       |
| **document_version** | string  | null    | No       |
| **parameters**       | mapping | null    | No       |
| **timeout_seconds**  | integer | null    | No       |
| **max_concurrency**  | string  | null    | No       |
| **max_errors**       | string  | null    | No       |
| **region**           | string  | null    | No       |

An SSM document defines the actions that SSM performs on your managed instances.

More information about SSM documents:

- [https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-ssm-docs.html](https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-ssm-docs.html)
- [https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/ssm.html#SSM.Client.create_document](https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-ssm-docs.html)

**Signature**

```python
def send_command(document_name: str,
                 targets: List[Dict[str, Any]] = None,
                 document_version: str = None,
                 parameters: Dict[str, Any] = None,
                 timeout_seconds: int = None,
                 max_concurrency: str = None,
                 max_errors: str = None,
                 region: str = None,
                 configuration: Dict[str, Dict[str, str]] = None,
                 secrets: Dict[str, Dict[str, str]] = None) -> Dict[str, Any]:
    pass

```
