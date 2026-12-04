![Logo](https://github.com/boonlogic/amber-python-sdk/blob/master/docs/BoonLogic.png?raw=true)

# Boon Amber Python SDK

- __Version 1__: [Boon Amber Version 1](https://boonlogic.github.io/amber-python-sdk/boonamber/v1)
- __Version 2__: [Boon Amber Version 2](https://boonlogic.github.io/amber-python-sdk/boonamber/v2)

## Prerequisites

- Python 3 with `venv` and `pip`, plus GNU `make` and `bash` for the Makefile targets.
- A Boon Amber account to run the examples or the test suite against the Amber server: a license key and secret for v2, a username and password for v1.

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

Put your credentials in `~/.Amber.license` (see [v2 credentials setup](https://github.com/boonlogic/amber-python-sdk/blob/master/boonamber/v2/README.md#credentials-setup) or [v1](https://github.com/boonlogic/amber-python-sdk/blob/master/boonamber/v1/README.md#credentials-setup)), or point `AMBER_LICENSE_FILE` at another license file. Select a profile other than `default` with `AMBER_PROFILE_NAME` (v2) or `AMBER_LICENSE_ID` (v1). Then run an example:

```
export PROFILE=default                                   # profile name in your license file
(cd examples/v2 && AMBER_PROFILE_NAME=$PROFILE python connect-example.py)
(cd examples/v2 && AMBER_PROFILE_NAME=$PROFILE python full-example.py)
make examplesv1-$PROFILE                                 # every v1 example with AMBER_LICENSE_ID=$PROFILE
```

`examples/v2/noisy_autotune.py` also needs `pandas`, `matplotlib` and Tk, which `requirements.txt` does not install, so run the v2 examples one at a time rather than with `make examplesv2-$PROFILE`.

## Test

The tests call a live Amber server, so they need a license profile. Run them in a shell without `AMBER_LICENSE_FILE`, `AMBER_PROFILE_NAME`, `AMBER_LICENSE_ID`, `AMBER_LICENSE_KEY`, `AMBER_SECRET_KEY` or `AMBER_SERVER` set, since those override the test profile:

```
export AMBER_TEST_LICENSE_FILE=/path/to/.Amber.license
export PROFILE=default                                   # profile name in that file
make testv2-$PROFILE                                     # v2 tests, coverage report in test/htmlcov
make testv1-$PROFILE                                     # v1 tests
```

The v2 tests need `AMBER_TEST_LICENSE_FILE`. Without it, the v1 tests read the profile from the AWS Secrets Manager secret `amber-test-users`, which needs AWS credentials with access to it.
