---
name: read_microservices_logs
target: Kubernetes
category: Utils
type: probe
module: chaosk8s.utils.probes
description: Fetch logs for the selected pods
layout: ../../../layouts/ActivityLayout.astro
setup: |
  const name = '{name}';
---

|            |                         |
| ---------- | ----------------------- |
| **Type**   | probe                   |
| **Module** | chaosk8s.probes         |
| **Name**   | read_microservices_logs |
| **Return** | mapping                 |

**Usage**

JSON

```json
{
  "name": "read-microservices-logs",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.probes",
    "func": "read_microservices_logs"
  }
}
```

YAML

```yaml
name: read-microservices-logs
provider:
  func: read_microservices_logs
  module: chaosk8s.probes
  type: python
type: probe
```

**Arguments**

| Name               | Type    | Default            | Required |
| ------------------ | ------- | ------------------ | -------- |
| **name**           | string  | null               | No       |
| **last**           | object  | null               | No       |
| **ns**             | string  | "default"          | No       |
| **from_previous**  | boolean | false              | No       |
| **label_selector** | string  | "name in ({name})" | No       |
| **container_name** | string  | null               | No       |

Fetch logs for all the pods with the label `"name"` set to `name` and return a dictionary with the keys being the pod's name and the values the logs of said pod. If `name` is not provided, use only the `label_selector` instead.

When your pod has several containers, you should also set `container_name` to clarify which container you want to read logs from.

If you provide `last`, this returns the logs of the last N seconds until now. This can be set to a fluent delta such as `10 minutes`.

You may also set `from_previous` to `True` to capture the logs of a previous pod's incarnation, if any.

**Signature**

```python
def read_microservices_logs(
        name: str = None,
        last: Union[str, NoneType] = None,
        ns: str = 'default',
        from_previous: bool = False,
        label_selector: str = 'name in ({name})',
        container_name: str = None,
        secrets: Dict[str, Dict[str, str]] = None) -> Dict[str, str]:
    pass
```
