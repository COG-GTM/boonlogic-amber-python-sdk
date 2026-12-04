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

Put your credentials in `~/.Amber.license` (see [v2 credentials setup](https://github.com/boonlogic/amber-python-sdk/blob/master/boonamber/v2/README.md#credentials-setup) or [v1](https://github.com/boonlogic/amber-python-sdk/blob/master/boonamber/v1/README.md#credentials-setup)), or set `AMBER_LICENSE_FILE` to the absolute path of another license file. Select a profile other than `default` with `AMBER_PROFILE_NAME` (v2) or `AMBER_LICENSE_ID` (v1). Unset any other `AMBER_*` variables first (such as `AMBER_USERNAME`, `AMBER_PASSWORD`, `AMBER_SERVER` or `AMBER_OAUTH_SERVER`): they override the selected profile, so the examples would run against that account. Use a test account: the v1 `pretrain-example.py`, `stream-example.py` and `stream-advanced.py` examples leave their sensors behind, and the v2 `stream-example.py` and `stream-advanced.py` examples leave their models behind (delete them afterwards with `delete_sensor` / `delete_model`). Then run an example:

```
export PROFILE_V2=default PROFILE_V1=default            # v2 and v1 profile names in your license file
(cd examples/v2 && AMBER_PROFILE_NAME=$PROFILE_V2 python connect-example.py)
(cd examples/v2 && AMBER_PROFILE_NAME=$PROFILE_V2 python full-example.py)
make examplesv1-$PROFILE_V1                              # every v1 example with AMBER_LICENSE_ID=$PROFILE_V1
```

`examples/v2/noisy_autotune.py` does not run as-is: it needs `pandas`, `matplotlib` and Tk, which `requirements.txt` does not install, and calls `AmberV2Client.from_environment()`, which the SDK no longer has. Run the other v2 examples one at a time rather than with `make examplesv2-$PROFILE_V2`.

## Test

The tests call a live Amber server and create and delete models labelled `python:v2:tests-*` (the model tests also delete any existing model labelled `python:v2:tests-models`), and the v1 tests create a sensor that a failed run leaves behind, so use a dedicated test account. Run them in a shell where no `AMBER_*` variable other than `AMBER_TEST_LICENSE_FILE` is set, since those override the test profile:

```
export AMBER_TEST_LICENSE_FILE=/path/to/.Amber.license
export PROFILE_V2=default PROFILE_V1=default            # v2 and v1 profile names in that file
make testv1-$PROFILE_V1                                  # v1 tests, coverage report in test/htmlcov
make testv2-$PROFILE_V2                                  # v2 tests, replaces test/htmlcov with the v2 report
```

The v2 tests need `AMBER_TEST_LICENSE_FILE`. Without it, the v1 tests read the profile from the AWS Secrets Manager secret `amber-test-users`, which needs AWS credentials with access to it.
