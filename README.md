# AutoPV Reports

<!-- TOC -->
* [AutoPV Reports](#autopv-reports)
  * [Requirements](#requirements)
  * [Initial Setup and Running the Service](#initial-setup-and-running-the-service)
  * [Commits](#commits)
    * [Semantic Versioning](#semantic-versioning)
  * [Unit Tests](#unit-tests)
  * [Folder Structure](#folder-structure)
    * [API Versioning (To be implemented)](#api-versioning-to-be-implemented)
<!-- TOC -->

## Requirements

1. Python 3.12

## Initial Setup and Running the Service

1. Install requirements

   `pip install -r requirements.txt`

2. Install autopv logger

    `pip install auto_logger-<version>`

3. Create `.env` file in the root directory and populate it with the `reports_hangar.env` located in the autopv_devops repository in `autopv_devops/env/services/reports` 

4. To run the app locally:

   `uvicorn api:app --host 127.0.0.1 --port 27032`


## Commits

This repository follows [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

This allows us to generate automated version tags and release notes upon merges back to main.

The commit message must always include the type e.g. `fix` and the scope e.g. `ARE-999`.

Some example commit messages would be:
- `fix(ARE-999): updated dxf report to match new layout structure`
- `feat(ARE-999): added new file deletion feature`
- `docs(ARE-999): updated readme`
- `refactor(ARE-999): cleaned up unused imports in boq_report.py`
- `chore(ARE-999): fixed linting across store files`
- `test(ARE-999): added tests for the dxf report`

### Semantic Versioning

Semantic versioning is used to track changes between releases. It allows us to track fixes, features and breaking changes.

When a branch is merged into `main` a tag is created based on the largest change in the release.

- Breaking Release (major version): X.0.0
- Feature Release (minor version): 1.X.0
- Fix Release (patch version): 1.1.X

Not all commit types will update the version tag.

- A `fix` type commit will update the tag e.g. 1.0.0 -> 1.0.1


    fix(ARE-999): updated design summary report tracker info

- A `feat` type commit will update the tag e.g. 1.0.0 -> 1.1.0


    feat(ARE-999): change incoming data pydantic models

- A `BREAKING CHANGE` type commit will update the tag e.g. 1.0.0 -> 2.0.0. `BREAKING CHANGE` must be in the footer of your commit message. This also allows you to still include a type in your commit message.


    feat(ARE-999): changed structure of pydantic models

    BREAKING CHANGE: reports are incompatible with old projects


> Note that any non-conforming commits should be rejected by the local pre-commit hooks in this repository.

## Unit Tests

Unit tests are handled by pytest. All test files are located in directory `/unit_tests`

Test files should be named starting with `test_` followed by the class being tested e.g. `test_render.py`.

All tests should also be named starting with `test_` followed by the method being tested, the relevant inputs and the expected result e.g. `test_get_mvs_when_called_with_sample_dc_dc_facility_returns_correct_output`

To run all tests:

   `pytest`

To run a specific test file:

   `pytest unit_tests/test_render.py`

To run a specific test function within a file:

   `pytest unit_tests/test_render.py::test_get_mvs_when_called_with_sample_dc_dc_facility_returns_correct_output`

## Folder Structure

`/src`: Contains the api routers, models, config, dependencies and utils required for endpoints.

`/unit_tests`: Contains all unit test files and test fixtures.

`/src/boq_report`: Contains components required to generate the Concept and Detailed Bill of Quantities Reports.

`/src/design_summary_report`: Contains components required to generate the Design Summary Report.

`/src/dxf_report`: Contains components required to generate the Concept and Detailed DXF Reports.

`/src/gis_report`: Contains components required to generate the GIS Schedule Report.

`/src/render_report`: Contains the components required to generate the Render Report.

`/src/yield_report`: Contains the components required to generate the Concept and Detailed Yield Reports.

`/src/static`: Contains images used in all reports.

`/src/templates`: Contains yaml files to dynamically structure reports.

### API Versioning (To be implemented)

API versioning is the process of tracking and managing changes in an API. Updating API endpoints can often cause breaking changes for the UI. API versioning allows for continuous development on both the UI and backend services as an endpoint can be updated to v2 while v1 is still being used by the UI. This allows for better parallel development.# apv_agentic
# apv-agentic
