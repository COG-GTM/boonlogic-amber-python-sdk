![Logo](https://github.com/boonlogic/amber-python-sdk/blob/master/docs/BoonLogic.png?raw=true)

# Boon Amber Python SDK

- __Version 1__: [Boon Amber Version 1](https://boonlogic.github.io/amber-python-sdk/boonamber/v1)
- __Version 2__: [Boon Amber Version 2](https://boonlogic.github.io/amber-python-sdk/boonamber/v2)

## Prerequisites

- Python 3.10 or newer with `venv` and `pip`, plus GNU `make` and `bash` for the Makefile targets.
- A Boon Amber account to run the examples or the tests against an Amber server: a license key and secret for v2, a username and password for v1.

## Install

```
pip install boonamber
```

## Setup for development

```
make init                      # creates ./local-env and installs requirements.txt (this package in editable mode)
source local-env/bin/activate
make help                      # lists the Makefile targets
```

## Build

```
pip install build
python3 -m build               # writes the sdist and wheel to dist/
```

## Usage

Put your credentials in `~/.Amber.license` (see the [v2](https://github.com/boonlogic/amber-python-sdk/blob/master/boonamber/v2/README.md) and [v1](https://github.com/boonlogic/amber-python-sdk/blob/master/boonamber/v1/README.md) credentials setup), or set `AMBER_LICENSE_FILE` to the absolute path of another license file. Pick a profile other than `default` with `AMBER_PROFILE_NAME` (v2) or `AMBER_LICENSE_ID` (v1). Other `AMBER_*` variables (`AMBER_USERNAME`, `AMBER_PASSWORD`, `AMBER_SERVER`, ...) override the profile, so unset them first.

The examples create models (v2) or sensors (v1) and some leave them behind, so use a test account:

```
export V1_PROFILE=my-v1-profile V2_PROFILE=my-v2-profile   # profile names in your license file
(cd examples/v2 && AMBER_PROFILE_NAME=$V2_PROFILE python connect-example.py)
(cd examples/v2 && AMBER_PROFILE_NAME=$V2_PROFILE python full-example.py)
make examplesv1-$V1_PROFILE    # every v1 example with AMBER_LICENSE_ID=$V1_PROFILE
```

`examples/v2/noisy_autotune.py` does not run as-is: it needs `pandas` and `matplotlib`, which `requirements.txt` does not install, and calls `AmberV2Client.from_environment()`, which the SDK no longer has. Run the v2 examples one at a time rather than with `make examplesv2-<profile>`.

## Test

The tests call a live Amber server and create and delete models and sensors, so use a dedicated test account and a shell where no `AMBER_*` variable other than `AMBER_TEST_LICENSE_FILE` is set:

```
export AMBER_TEST_LICENSE_FILE=/path/to/.Amber.license
export V1_PROFILE=my-v1-profile V2_PROFILE=my-v2-profile   # profile names in that file
make testv1-$V1_PROFILE        # v1 tests; the profile needs v1 username/password; coverage report in test/htmlcov
make testv2-$V2_PROFILE        # v2 tests; the profile needs a v2 license/secret; replaces test/htmlcov with the v2 report
```

v1 and v2 profiles hold different credentials and servers, so give each suite its own profile name in the license file. Some v2 tests also load `~/.Amber.license` with profile `default`; if that file exists, it needs a `default` profile, or move it aside while testing.

Without `AMBER_TEST_LICENSE_FILE`, the v1 tests read the profile from the AWS Secrets Manager secret `amber-test-users`, which needs AWS credentials with access to it.
