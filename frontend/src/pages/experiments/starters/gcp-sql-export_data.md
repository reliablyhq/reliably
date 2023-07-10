---
name: export_data
target: Google Cloud
category: SQL
type: action
module: chaosgcp.sql.actions
description: Exports data from a Cloud SQL instance to a Cloud Storage bucket
layout: ../../../layouts/ActivityLayout.astro
---

|            |                      |
| ---------- | -------------------- |
| **Type**   | action               |
| **Module** | chaosgcp.sql.actions |
| **Name**   | export_data          |
| **Return** | mapping              |

**Usage**

JSON

```json
{
  "name": "export-data",
  "type": "action",
  "provider": {
    "type": "python",
    "module": "chaosgcp.sql.actions",
    "func": "export_data",
    "arguments": {
      "instance_id": "",
      "storage_uri": ""
    }
  }
}
```

YAML

```yaml
name: export-data
provider:
  arguments:
    instance_id: ""
    storage_uri: ""
  func: export_data
  module: chaosgcp.sql.actions
  type: python
type: action
```

**Arguments**

| Name                    | Type    | Default | Required |
| ----------------------- | ------- | ------- | -------- |
| **instance_id**         | string  |         | Yes      |
| **storage_uri**         | string  |         | Yes      |
| **project_id**          | string  | null    | No       |
| **file_type**           | string  | "sql"   | No       |
| **databases**           | list    | null    | No       |
| **tables**              | list    | null    | No       |
| **export_schema_only**  | boolean | false   | No       |
| **wait_until_complete** | boolean | true    | No       |

Data is exported as a SQL dump or CSV file.

See [https://cloud.google.com/sql/docs/postgres/admin-api/v1beta4/instances/export](https://cloud.google.com/sql/docs/postgres/admin-api/v1beta4/instances/export)

**Signature**

```python
def export_data(instance_id: str,
                storage_uri: str,
                project_id: str = None,
                file_type: str = 'sql',
                databases: List[str] = None,
                tables: List[str] = None,
                export_schema_only: bool = False,
                wait_until_complete: bool = True,
                configuration: Dict[str, Dict[str, str]] = None,
                secrets: Dict[str, Dict[str, str]] = None) -> Dict[str, Any]:
    pass
```
