---
name: put_parameter
target: AWS
category: SSM
type: action
module: chaosaws.ssm.actions
description: Add or update a parameter in the Systems Manager Parameter Store
layout: ../../../layouts/ActivityLayout.astro
---

|            |                      |
| ---------- | -------------------- |
| **Type**   | action               |
| **Module** | chaosaws.ssm.actions |
| **Name**   | put_parameter        |
| **Return** | mapping              |

**Usage**

JSON

```json
{
  "name": "put-parameter",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosaws.ssm.actions",
    "func": "put_parameter",
    "arguments": {
      "name": "",
      "value": ""
    }
  }
}
```

YAML

```yaml
name: put-parameter
provider:
  arguments:
    name: ""
    value: ""
  func: put_parameter
  module: chaosaws.ssm.actions
  type: python
type: action
```

**Arguments**

| Name                | Type    | Default | Required |
| ------------------- | ------- | ------- | -------- |
| **name**            | string  |         | Yes      |
| **value**           | string  |         | Yes      |
| **description**     | string  | null    | No       |
| **type**            | string  | null    | No       |
| **key_id**          | string  | null    | No       |
| **overwrite**       | boolean | false   | No       |
| **allowed_pattern** | string  | null    | No       |
| **tags**            | list    | null    | No       |
| **tier**            | string  | null    | No       |
| **policies**        | string  | null    | No       |
| **data_type**       | string  | null    | No       |

- name (str): name of the parameter
- value (str): value of the parameter
- description (str): information about the parameter
- type (str): type of the paramater value, such as 'String'
- key_id (str): KMS key id to use while encrypting the parameter value
- overwrite (bool): allow the parameter value to be overwritten
- allowed_pattern (str): regex to validate parameter value
- tags (List[Dict[str, str]]): metadata about the parameter
- tier (str): storage classes such as 'Advanced' to allow larger parameter values
- policies (str): storage policies such as expiration in JSON format
- data_type (str): data type for String. Allows the validation of AMI IDs

**Example configuration within experiment**

```json
{
  "name": "Activate Chaos",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosaws.ssm.actions",
    "func": "put_parameter",
    "arguments": {
      "name": "chaos_trigger",
      "value": true,
      "overwrite": true,
      "type": "SecureString"
    }
  }
}
```

**Signature**

```python
def put_parameter(name: str,
                  value: str,
                  description: str = None,
                  type: str = None,
                  key_id: str = None,
                  overwrite: bool = False,
                  allowed_pattern: str = None,
                  tags: List[Dict[str, str]] = None,
                  tier: str = None,
                  policies: str = None,
                  data_type: str = None,
                  configuration: Dict[str, Dict[str, str]] = None,
                  secrets: Dict[str, Dict[str, str]] = None) -> Dict[str, Any]:
    pass

```
