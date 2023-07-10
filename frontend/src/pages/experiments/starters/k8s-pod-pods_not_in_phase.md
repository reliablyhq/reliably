---
name: pods_not_in_phase
target: Kubernetes
category: Pod
type: probe
module: chaosk8s.pod.probes
description: Lookup a pod by `label_selector` in the namespace `ns`
layout: ../../../layouts/ActivityLayout.astro
---

|            |                     |
| ---------- | ------------------- |
| **Type**   | probe               |
| **Module** | chaosk8s.pod.probes |
| **Name**   | pods_not_in_phase   |
| **Return** | boolean             |

**Usage**

JSON

```json
{
  "name": "pods-not-in-phase",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk8s.pod.probes",
    "func": "pods_not_in_phase",
    "arguments": {
      "label_selector": ""
    }
  }
}
```

YAML

```yaml
name: pods-not-in-phase
provider:
  arguments:
    label_selector: ""
  func: pods_not_in_phase
  module: chaosk8s.pod.probes
  type: python
type: probe
```

**Arguments**

| Name               | Type   | Default   | Required |
| ------------------ | ------ | --------- | -------- |
| **label_selector** | string |           | Yes      |
| **phase**          | string | "Running" | No       |
| **ns**             | string | "default" | No       |

Raises :exc:`chaoslib.exceptions.ActivityFailed` when the pod is in the
given phase and should not have.

**Signature**

```python
def pods_not_in_phase(label_selector: str,
                      phase: str = 'Running',
                      ns: str = 'default',
                      secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass
```
