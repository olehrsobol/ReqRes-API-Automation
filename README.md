# ReqRes-API-Automation

API automation project for the <a href="https://reqres.in/">ReqRes</a> public REST API built with Python, Pytest, Requests, and JSON Schema.

The project demonstrates a maintainable QA automation framework with a reusable API client, data-driven tests, contract testing, and Allure reporting.

> <strong>Tech Stack</strong>

- Python 3.12
- Pytest
- Requests
- JSON Schema (jsonschema + referencing)
- python-dotenv
- Allure
- GitHub Actions

## Test Coverage

Automated test cases covering the key ReqRes API flows: positive, negative, and edge cases.

**Users: read**
- Users list and pagination metadata
- Valid and invalid page numbers
- Pages do not overlap, all pages add up to the total
- Single user data and required fields
- Non-existing, negative, and non-numeric user IDs
- Consistency between the list and the single user endpoint

**Users: write**
- Create user (including unicode data, unique IDs, creation timestamp)
- Update user (PUT)
- Partial update (PATCH)
- Delete user (204, empty body)

**Authentication**
- Login with valid credentials
- Registration with valid credentials
- Validation errors: missing email, missing password, empty payload
- Unknown user
- Error responses contain no token

**Resources**
- Resources list
- Single resource, valid color and year
- Non-existing resource IDs

**Contract testing**
- Success and error responses validated against JSON Schemas

**Reliability**
- Delayed response within the timeout
- Client-side timeout exception
- Response time threshold
- Content-Type header
- Repeated GET returns identical data

## Framework Features

- Reusable API client: all HTTP calls live in one class, tests contain only scenarios and assertions
- Data-driven tests: parametrized scenarios with readable case IDs defined next to the test data
- Contract testing: JSON Schema (Draft 2020-12) with `$ref` resolution between schemas, all contract cases in one parametrized table
- Offline unit tests for the schema validator, so a schema bug cannot silently turn contract tests into no-ops
- Shared session fixture, one HTTP session per test run
- Safe retries: only GET requests, only on connection errors and 429 / 502 / 503 / 504; read timeouts are never retried
- Reusable assertions with clear failure messages (status code, error body, timestamps)
- Timestamps are checked with a tolerance to avoid flaky failures caused by clock skew
- Allure report: Epic → Feature → Story hierarchy, test severity, a step for every API call
- Request, request body, status code, response time, and response body are attached to the report automatically
- API key is sent as a header and is never written to the report
- Strict markers: a typo in a marker fails the run instead of being ignored
- Configuration through environment variables
- CI: GitHub Actions workflow with offline unit tests, API tests, manual marker selection, a weekday schedule, and Allure results as a build artifact

## Project Structure

```
.
├── .github/workflows/api_tests.yml   # CI pipeline
├── data/
│   └── payloads.py                   # test data and case IDs
├── endpoints/
│   └── reqres_client.py              # API client (session, retries, Allure attachments)
├── schemas/                          # JSON Schemas of API responses
├── tests/
│   ├── test_users_read.py            # users list, pagination, single user
│   ├── test_users_write.py           # create, update, patch, delete
│   ├── test_auth.py                  # login and registration
│   ├── test_resources.py             # resources endpoints
│   ├── test_contract.py              # JSON Schema contract tests
│   ├── test_reliability.py           # timeouts, delays, response time
│   └── unit/                         # offline tests for the schema validator
├── utils/
│   ├── config.py                     # base URL, API key, timeout (from env variables)
│   ├── assertions.py                 # reusable assertions
│   └── schema_validator.py           # schema loading and validation
├── conftest.py                       # fixtures, Allure epic label
├── pytest.ini                        # markers and default options
└── requirements.txt
```

## Running the Tests

```bash
# 1. Install
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure the API key (or .env)
export REQRES_API_KEY="your-api-key"
# PowerShell: $env:REQRES_API_KEY="your-api-key"
# Optional: REQRES_BASE_URL (default https://reqres.in), REQRES_TIMEOUT (default 10)

# 3. Run
pytest -v
pytest -m smoke                    # only the smoke suite
pytest -m "contract or auth"       # combine markers
pytest -m unit                     # offline tests, no network required
pytest -k pagination               # only a part of the suite

# 4. Open the Allure report (requires Allure CLI)
allure serve allure-results
```

Available markers: `smoke`, `regression`, `users`, `resources`, `auth`, `contract`, `reliability`, `unit`.

ReqRes is a mock API: POST, PUT, PATCH, and DELETE do not persist data, so write tests validate only the response and do not read the change back. For CI, add the repository secret `REQRES_API_KEY` (Settings → Secrets and variables → Actions); secrets are not available to pull requests from forks.

> <strong>Purpose</strong>

This project is a QA automation portfolio piece. It shows how to structure an API test framework that is readable, maintainable, and easy to extend, and how to make test results transparent with Allure reports and contract tests. ReqRes is a public service for testing and prototyping; this project is not affiliated with it.
