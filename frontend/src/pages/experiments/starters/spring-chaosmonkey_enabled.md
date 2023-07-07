---
name: chaosmonkey_enabled
target: Spring
category: Spring
type: probe
module: chaosspring.spring.probes
description: Enquire whether Chaos Monkey is enabled on the specified service
layout: ../../layouts/ActivityLayout.astro
---

|                       |               |
| --------------------- | ------------- |
| **Type**              | probe |
| **Module**            | chaosspring.probes |
| **Name**              | chaosmonkey_enabled |
| **Return**              | boolean |

**Usage**

JSON

```json
{
  "name": "chaosmonkey-enabled",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosspring.probes",
    "func": "chaosmonkey_enabled",
    "arguments": {
      "base_url": ""
    }
  }
}
```

YAML

```yaml
name: chaosmonkey-enabled
provider:
  arguments:
    base_url: ''
  func: chaosmonkey_enabled
  module: chaosspring.probes
  type: python
type: probe
```

**Arguments**

| Name | Type | Default | Required |
| --------------------- | ------------- | ------------- | ------------- |
| **base_url**      | string |  | Yes |
| **headers**      | mapping | null | No |
| **timeout**      | number | null | No |

**Signature**

```python
def chaosmonkey_enabled(base_url: str,
                        headers: Dict[str, Any] = None,
                        timeout: float = None,
                        configuration: Dict[str, Dict[str, str]] = None,
                        secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass
```