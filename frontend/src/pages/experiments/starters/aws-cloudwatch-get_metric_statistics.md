---
name: get_metric_statistics
target: AWS
category: CloudWatch
type: probe
module: chaosaws.cloudwatch.probes
description: Get the value of a statistical calculation for a given metric
layout: ../../../layouts/ActivityLayout.astro
---

|            |                            |
| ---------- | -------------------------- |
| **Type**   | probe                      |
| **Module** | chaosaws.cloudwatch.probes |
| **Name**   | get_metric_statistics      |
| **Return** | None                       |

**Usage**

JSON

```json
{
  "name": "get-metric-statistics",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosaws.cloudwatch.probes",
    "func": "get_metric_statistics",
    "arguments": {
      "namespace": "",
      "metric_name": ""
    }
  }
}
```

YAML

```yaml
name: get-metric-statistics
provider:
  arguments:
    metric_name: ""
    namespace: ""
  func: get_metric_statistics
  module: chaosaws.cloudwatch.probes
  type: python
type: probe
```

**Arguments**

| Name                   | Type    | Default | Required |
| ---------------------- | ------- | ------- | -------- |
| **namespace**          | string  |         | Yes      |
| **metric_name**        | string  |         | Yes      |
| **dimension_name**     | string  | null    | No       |
| **dimension_value**    | string  | null    | No       |
| **dimensions**         | list    | null    | No       |
| **duration**           | integer | 60      | No       |
| **offset**             | integer | 0       | No       |
| **statistic**          | string  | null    | No       |
| **extended_statistic** | string  | null    | No       |
| **unit**               | string  | null    | No       |

The period for which the calculation will be performed is specified by a duration and an offset from the current time. Both are specified in seconds.

Example: A duration of 60 seconds and an offset of 30 seconds will yield a
statistical value based on the time interval between 30 and 90 seconds in the past.

Is required one of: dimension_name, dimension_value: Required to search for ONE dimension

dimensions: Required to search for dimensions combinations, are expected as a list of dictionary objects: `[{‘Name’: ‘Dim1’, ‘Value’: ‘Val1’}, {‘Name’: ‘Dim2’, ‘Value’: ‘Val2’}, ...]`

More information about input parameters are available in the documentation
[https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/cloudwatch.html#CloudWatch.Client.get_metric_statistics](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/cloudwatch.html#CloudWatch.Client.get_metric_statistics)

**Signature**

```python
def get_metric_statistics(namespace: str,
                          metric_name: str,
                          dimension_name: str = None,
                          dimension_value: str = None,
                          dimensions: List[Dict[str, str]] = None,
                          duration: int = 60,
                          offset: int = 0,
                          statistic: str = None,
                          extended_statistic: str = None,
                          unit: str = None,
                          configuration: Dict[str, Dict[str, str]] = None,
                          secrets: Dict[str, Dict[str, str]] = None):
    pass

```
