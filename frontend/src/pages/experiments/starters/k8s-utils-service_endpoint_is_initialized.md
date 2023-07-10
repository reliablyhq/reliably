---
name: service_endpoint_is_initialized
target: Kubernetes
category: Utils
type: probe
module: chaosk8s.utils.probes
description: |
  Lookup a service endpoint by its name and returns an exception if it is not found or not initialized
layout: ../../../layouts/ActivityLayout.astro
setup: |
  const name = '{name}';
---

|            |                                 |
| ---------- | ------------------------------- |
| **Type**   | probe                           |
| **Module** | chaosk8s.probes                 |
| **Name**   | service_endpoint_is_initialized |
| **Return** | None                            |

**Usage**

JSON

```json
{
  "name": "service-endpoint-is-initialized",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.probes",
    "func": "service_endpoint_is_initialized",
    "arguments": {
      "name": ""
    }
  }
}
```

YAML

```yaml
name: service-endpoint-is-initialized
provider:
  arguments:
    name: ""
  func: service_endpoint_is_initialized
  module: chaosk8s.probes
  type: python
type: probe
```

**Arguments**

| Name               | Type   | Default            | Required |
| ------------------ | ------ | ------------------ | -------- |
| **name**           | string |                    | Yes      |
| **ns**             | string | "default"          | No       |
| **label_selector** | string | "name in ({name})" | No       |

Raises :exc:`FailedProbe` if the service was not found or not initialized.

**Signature**

```python
def service_endpoint_is_initialized(name: str,
                                    ns: str = 'default',
                                    label_selector: str = 'name in ({name})',
                                    secrets: Dict[str, Dict[str, str]] = None):
    pass
```
