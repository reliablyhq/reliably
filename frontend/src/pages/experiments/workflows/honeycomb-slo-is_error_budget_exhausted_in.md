---
name: is_error_budget_exhausted_in
target: Honeycomb
category: SLO
type: probe
module: chaoshoneycomb.slo.probes
description: Will the error budget be exhausted within the next amount of minutes?
layout: src/layouts/ActivityLayout.astro
---

|            |                 |
| ---------- | --------------- |
| **Type**   | probe          |
| **Module** | chaoshoneycomb.slo.probes |
| **Name**   | has_budget_decreased_by      |
| **Return** | boolean            |

**Usage**

JSON

```json
{
  "name": "is-error-budget-exhausted-in",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaoshoneycomb.slo.probes",
    "func": "is_error_budget_exhausted_in",
    "arguments": {
      "dataset_slug": "",
      "slo_id": ""
    }
  }
}
```

YAML

```yaml
name: is-error-budget-exhausted-in
provider:
  arguments:
    dataset_slug: ''
    slo_id: ''
  func: is_error_budget_exhausted_in
  module: chaoshoneycomb.slo.probes
  type: python
type: probe
```

**Arguments**

| Name           | Type    | Default | Required | Title  | Description                        |
| -------------- | ------- | ------- | -------- | ------ | ---------------------------------- |
| **dataset_slug** | string  |     | Yes       | Dataset | Dataset slug |
| **slo_id**        | string |        | Yes       | SLO Identifier    |      |
| **minutes**        | integer | 60      | Yes       | Window of Error Budget Left    |   How long we expect to have error budget for still in minutes  |

**Signature**

```python
def is_error_budget_exhausted_in(
        dataset_slug: str,
        slo_id: str,
        minutes: int = 60,
        configuration: Dict[str, Dict[str, str]] = None,
        secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass
```
