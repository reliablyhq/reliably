---
name: query
target: Prometheus
category: Prometheus
type: probe
module: chaosprometheus.prometheus.probes
description: |
  Run an instant query against a Prometheus server and returns its result as-is
layout: ../../../layouts/ActivityLayout.astro
---

|            |                        |
| ---------- | ---------------------- |
| **Type**   | probe                  |
| **Module** | chaosprometheus.probes |
| **Name**   | query                  |
| **Return** | mapping                |

**Usage**

JSON

```json
{
  "name": "query",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosprometheus.probes",
    "func": "query",
    "arguments": {
      "query": ""
    }
  }
}
```

YAML

```yaml
name: query
provider:
  arguments:
    query: ""
  func: query
  module: chaosprometheus.probes
  type: python
type: probe
```

**Arguments**

| Name        | Type   | Default | Required |
| ----------- | ------ | ------- | -------- |
| **query**   | string |         | Yes      |
| **when**    | string | null    | No       |
| **timeout** | number | null    | No       |

**Signature**

```python
def query(query: str,
          when: str = None,
          timeout: float = None,
          configuration: Dict[str, Dict[str, str]] = None,
          secrets: Dict[str, Dict[str, str]] = None) -> Dict[str, Any]:
    pass
```
