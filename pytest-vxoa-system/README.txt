Pytest VXOA System Suite - Fresh Setup and Run Guide

1. Purpose
This package contains the pytest-based VXOA system test runner.
Main entry point:

	run_tests.py

Use this guide for a fresh setup: install dependencies, configure environment,
add testbed JSON files, and run tests.


2. Package layout expected by customers

Suite package root:
	<workspace>/pytest-vxoa-system

Shared utilities package root:
	<workspace>/pytest-tools-lib

Requirements file for this suite:
	<workspace>/pytest-vxoa-system/Requirements.txt

Testbed JSON location:
	<workspace>/pytest-tools-lib/testbed_json/testbed_files/


3. Which Requirements.txt should be used?

Use the suite-local requirements file:

	<workspace>/pytest-vxoa-system/Requirements.txt

This is the primary dependency source for this runner.

Also note:
- The suite imports shared modules from `pytest-tools-lib`
- So fresh setup requires both:
  1) `pip install -r Requirements.txt`
  2) `PYTHONPATH` including `pytest-tools-lib`


4. Python environment setup

Use your approved Python 3 runtime.

Example:

```
export WORKSPACE=<workspace>
cd "$WORKSPACE/pytest-vxoa-system"

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r Requirements.txt
```


5. PYTHONPATH setup

The suite imports files like `unittest_globals.py` and `Testbed.py` from
`pytest-tools-lib`, so `PYTHONPATH` must include both package roots.

```
export WORKSPACE=<workspace>
export PYTHONPATH="$WORKSPACE/pytest-tools-lib:$WORKSPACE/pytest-vxoa-system:$PYTHONPATH"
```


6. Required testbed.json setup (mandatory)

Before running on any testbed (TB), add the matching TB JSON file under:

	<workspace>/pytest-tools-lib/testbed_json/testbed_files/

Filename rule:
- lowercase filename is recommended (not mandatory)

Example:
- if testbed name is `SQA-BGP3`, required file is:

	<workspace>/pytest-tools-lib/testbed_json/testbed_files/sqa-bgp3.json

Helpful references:
- sample (use this as the reference template): `pytest-tools-lib/testbed_json/testbed_files/sample_testbed.json`
- generator: `pytest-tools-lib/create_testbed_json.py`

Important:
- Scripts will not run for a TB unless its corresponding JSON file is present.


7. Testbed selection

The suite uses `PYUNIT_TESTBED`.

If `PYUNIT_TESTBED` is not set, it falls back to `Testbed_name` from
`config.csv`.

Recommended:

```
export PYUNIT_TESTBED=SQA-BGP3
```

Then ensure this file exists:

	<workspace>/pytest-tools-lib/testbed_json/testbed_files/sqa-bgp3.json

Legacy framework flags (optional)

Keep these values as-is if they already exist in your environment:

```
CHECK_ERROR_LOG=DISABLED
CHECK_SNAPSHOT_AND_LOG_ERRORS=DISABLED
FILE_JIRA=DISABLED
```

Notes:
- These flags were used in our internal framework.
- They may not be required for customer execution.
- Some scripts still check them, so keeping them as `DISABLED` is safe.


8. How to run the test script

Run by marker/group (`-m`):

```
cd "$WORKSPACE/pytest-vxoa-system"
python run_tests.py -m <marker_name>
```

Example:

```
python run_tests.py -m sanity
```

Run multiple markers:

```
python run_tests.py -m sanity,regression
```

Run a specific test path (`-k`):

```
python run_tests.py -k testsuites/<path_to_test_file>.py::TestClass::test_name
```

Stop on first failure:

```
python run_tests.py -m sanity -x
```


9. Recommended full example from scratch

```
export WORKSPACE=<workspace>

cd "$WORKSPACE/pytest-vxoa-system"

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r Requirements.txt

export PYTHONPATH="$WORKSPACE/pytest-tools-lib:$WORKSPACE/pytest-vxoa-system:$PYTHONPATH"
export PYUNIT_TESTBED=SQA-BGP3

python run_tests.py -m sanity
```


10. Output files

Results are written under:

	TestResult/

Typical outputs:
- `pytest_log.txt`
- HTML report
- JUnit XML report


11. Jenkins note

For Jenkins jobs, perform the same setup before running tests:
- activate Python virtual environment
- install `Requirements.txt`
- export `PYTHONPATH`
- export `PYUNIT_TESTBED`
- ensure required testbed JSON exists for the selected TB


12. Minimum checklist before running

[ ] Python virtual environment created
[ ] `pip install -r Requirements.txt` completed
[ ] `PYTHONPATH` includes `pytest-tools-lib`
[ ] `PYUNIT_TESTBED` set correctly or `config.csv` updated
[ ] matching testbed JSON added under `testbed_json/testbed_files/`
[ ] run command executed from `pytest-vxoa-system/`
