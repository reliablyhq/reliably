---
name: domains_should_not_expire_in
target: Gandi
category: Domains
type: tolerance
module: chaosgandi.domains.tolerances
description: |
  Go through the list of Gandi domains and fails if any expires before the given date threshold as a relative time to now
layout: ../../../layouts/ActivityLayout.astro
---

|            |                               |
| ---------- | ----------------------------- |
| **Type**   | tolerance                     |
| **Module** | chaosgandi.domains.tolerances |
| **Name**   | domains_should_not_expire_in  |
| **Return** | None                          |

**Usage**

JSON

```json
{
  "steady-state-hypothesis": {
    "title": "...",
    "probes": [
      {
        "type": "probe",
        "tolerance": {
          "name": "domains-should-not-expire-in",
          "type": "tolerance",
          "provider": {
            "type": "python",
            "module": "chaosgandi.domains.tolerances",
            "func": "domains_should_not_expire_in"
          }
        },
        "...": "..."
      }
    ]
  }
}
```

YAML

```yaml
steady-state-hypothesis:
  probes:
    "...": "..."
    tolerance:
      name: domains-should-not-expire-in
      provider:
        func: domains_should_not_expire_in
        module: chaosgandi.domains.tolerances
        type: python
      type: tolerance
    type: probe
  title: "..."
```

**Arguments**

| Name      | Type   | Default   | Required |
| --------- | ------ | --------- | -------- |
| **value** | list   | null      | No       |
| **when**  | string | "1 month" | No       |

Tolerances declare the `value` argument which is automatically injected by Chaos Toolkit as the output of the probe they are evaluating.

**Signature**

```python
def domains_should_not_expire_in(value: List[Dict[str, Any]] = None,
                                 when: str = '1 month'):
    pass
```
