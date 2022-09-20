# Backend service of Reliably

## Development

### Setting up

You will need the following installed:

* Python 3.10+ and a local virtual environment
* Docker
* Docker-compose
* The postgresql 14 docker image

In your virtual environment, from the `backend` directory,
run the following command:

```
$ pip install --prefer-binary requirements/dev.txt
$ pip install -e .
```

### Running tests

To run all the tests, use:

```
$ pytest
```

To run a single test file:

```
$ pytest tests/test_router.py
```


To run a single test:

```
$ pytest tests/test_router.py::test_load_all_routers
```

Tests will output the coverage, please try to keep a 100% code coverage or
close to that.

### Linting

Before pushing, make sure to run the following:

```
$ make format
$ make lint
```

The linting also evaluates the compliance with typing annotation (using `mypy`).
You need an OK from mypy before you push (or the CI will fail anyway).

When a particular line is complicated to type properly, you can add a comment
to that line:

```python
  # type: ignore
```

(preserve the two leading spaces)
