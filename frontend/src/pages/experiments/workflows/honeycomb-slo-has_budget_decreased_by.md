---
name: has_budget_decreased_by
target: Honeycomb
category: SLO
type: probe
module: chaoshoneycomb.slo.probes
description: Has one of the burn rate of a SLO dropped suddenly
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
  "name": "has-budget-decreased-by",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaoshoneycomb.slo.probes",
    "func": "has_budget_decreased_by",
    "arguments": {
      "dataset_slug": "",
      "slo_id": ""
    }
  }
}
```

YAML

```yaml
name: has-budget-decreased-by
provider:
  arguments:
    dataset_slug: ''
    slo_id: ''
  func: has_budget_decreased_by
  module: chaoshoneycomb.slo.probes
  type: python
type: probe
```

**Arguments**

| Name           | Type    | Default | Required | Title  | Description                        |
| -------------- | ------- | ------- | -------- | ------ | ---------------------------------- |
| **dataset_slug** | string  |     | Yes       | Dataset | Dataset slug |
| **slo_id**        | string |        | Yes       | SLO Identifier    |      |
| **amount**        | number |  25.0      | Yes       | Drop Treshold    |   Percentage of drop we are expecting to not go over during our window   |

**Signature**

```python
def has_budget_decreased_by(dataset_slug: str,
                            slo_id: str,
                            amount: float = 25.0,
                            configuration: Dict[str, Dict[str, str]] = None,
                            secrets: Dict[str, Dict[str, str]] = None) -> bool:
    pass
```
