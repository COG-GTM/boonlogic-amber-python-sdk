![Logo](https://github.com/boonlogic/amber-python-sdk/blob/master/docs/BoonLogic.png?raw=true)

# Boon Amber Python SDK

- __Version 1__: [Boon Amber Version 1](https://boonlogic.github.io/amber-python-sdk/boonamber/v1)
- __Version 2__: [Boon Amber Version 2](https://boonlogic.github.io/amber-python-sdk/boonamber/v2)

## Prerequisites

- Python 3 with `venv` and `pip`, plus GNU `make` and `bash` for the Makefile targets.
- A Boon Amber account (license key and secret) to run the examples or the test suite against the Amber server.

## Install

To use the SDK in your own project:

```
pip install boonamber
```

## Setup for development

```
make init                      # creates ./local-env and installs requirements.txt (includes this package in editable mode)
source local-env/bin/activate
make help                      # lists all Makefile targets
```

## Build

```
python3 -m build               # writes the sdist and wheel to dist/
```

## Run

Put your credentials in `~/.Amber.license` (see [v2 credentials setup](boonamber/v2/README.md#credentials-setup) or [v1](boonamber/v1/README.md#credentials-setup)), or set `AMBER_LICENSE_FILE` and `AMBER_PROFILE_NAME` (v2 also reads `AMBER_LICENSE_KEY`, `AMBER_SECRET_KEY` and `AMBER_SERVER`). Then run an example:

```
(cd examples/v2 && python connect-example.py)            # one v2 example
AMBER_PROFILE_NAME=<profile> make examplesv2-<profile>   # every v2 example (v2 reads the profile from AMBER_PROFILE_NAME)
make examplesv1-<profile>                                # every v1 example with AMBER_LICENSE_ID=<profile>
```

## Test

The tests call a live Amber server, so they need a license profile:

```
export AMBER_TEST_LICENSE_FILE=/path/to/.Amber.license
make testv2-<profile>          # v2 tests, coverage report in test/htmlcov
make testv1-<profile>          # v1 tests
```

The v2 tests need `AMBER_TEST_LICENSE_FILE`. Without it, the v1 tests read the profile from the AWS Secrets Manager secret `amber-test-users`, which needs AWS credentials with access to it.
