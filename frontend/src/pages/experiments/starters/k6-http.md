---
name: http
target: k6
category: k6
type: probe
module: chaosk6.k6.probes
description: |
  Probe an endpoint to make sure it responds to an http request with the expected HTTP status code
layout: ../../../layouts/ActivityLayout.astro
---

|            |                |
| ---------- | -------------- |
| **Type**   | probe          |
| **Module** | chaosk6.probes |
| **Name**   | http           |
| **Return** | boolean        |

**Usage**

JSON

```json
{
  "name": "http",
  "type": "probe",
  "provider": {
    "type": "python",
    "module": "chaosk6.probes",
    "func": "http",
    "arguments": {
      "endpoint": ""
    }
  }
}
```

YAML

```yaml
name: http
provider:
  arguments:
    endpoint: ""
  func: http
  module: chaosk6.probes
  type: python
type: probe
```

**Arguments**

| Name         | Type    | Default | Required |
| ------------ | ------- | ------- | -------- |
| **endpoint** | string  |         | Yes      |
| **method**   | string  | "GET"   | No       |
| **status**   | integer | 200     | No       |
| **body**     | string  | ""      | No       |
| **headers**  | mapping | {}      | No       |
| **vus**      | integer | 1       | No       |
| **duration** | string  | ""      | No       |
| **debug**    | boolean | false   | No       |
| **timeout**  | integer | 1       | No       |

Depending on the endpoint and your payload, this action might be destructive. Use with caution.

- endpoint (str): The URL to the endpoint to probe
- method (str): A valid http request method name, like GET, POST, PUT, DELETE,OPTIONS, or PATCH
- status (int): The expected HTTP Response status code.
- vus (int): The amount of concurrent virtual users accessing the endpoint
- duration (str): How long to probe the endpoint. Expressed as a duration string, i.e "20s", "1m", "1h" etc.
- timeout (int): Timeout duration for http requests. Defaults to 1 second

**Signature**

```python
def http(endpoint: str,
         method: str = 'GET',
         status: int = 200,
         body: str = '',
         headers: dict = {},
         vus: int = 1,
         duration: str = '',
         debug: bool = False,
         timeout: int = 1) -> bool:
    pass
```
