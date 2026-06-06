# Test Matrix & Patterns

Guidelines for test coverage and execution strategies per GCP service.

## Test Structure

```
tests/
├── <service>/
│   ├── __init__.py
│   ├── conftest.py        # Fixtures, emulator setup
│   ├── test_<feature>.py  # One assertion per test
│   └── test_<feature>_integration.py  # Slower, hits real/sandbox
└── fixtures/
    └── <service>/         # Shared test data
```

## By Service

### GCS (Google Cloud Storage)

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest + fsspec | `memory://` virtual FS | No emulator needed |
| Integration | pytest | GCS Sandbox bucket (test project) | `gsutil mb -b` one-time |
| Contract | pytest | Real GCS after deploy | Canary read on live bucket |

**Pattern**: Mock storage.py functions in unit tests; integration tests use Sandbox.

### BigQuery

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest | BigQuery Sandbox (free) | `bq mk --dataset` ephemeral |
| Integration | pytest | Dev dataset (`_test` suffix) | CI env var `BQ_DATASET` |
| Stored Proc | pytest | Execute against test dataset | Run `bq query --use_legacy_sql=false <sp.sql>` in fixture |

**Pattern**: One test per SP; parametrize with table-driven data (INPUT=[...], EXPECTED=[...]). Assert audit row in ops.sp_runs.

### Cloud Run

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest + FastAPI TestClient | In-memory app | No container needed |
| Integration | pytest | Local Docker or Cloud Run in dev | `docker run` or `gcloud run services describe` |
| E2E | pytest | Deployed service endpoint | Hit /healthz + /ingest, verify response |

**Pattern**: TestClient for /healthz, /ingest, /pubsub handlers. Mock GCS/BQ clients in unit tests.

### Pub/Sub

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest | Pub/Sub emulator (docker or local) | Start before `pytest`; env `PUBSUB_EMULATOR_HOST` |
| Integration | pytest | Dev Pub/Sub topic | Publish test message, assert subscriber received |
| DLT | pytest | Dev DLT topic | Pub message that fails 5 times, assert in DLT |

**Pattern**: Use `@pytest.fixture` to start emulator; cleanup on teardown.

### Workflows

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest | YAML schema validation | `yamllint` + `gcloud workflows validate` |
| Integration | pytest | Dev Workflows execution | Deploy test WF, `gcloud workflows run` with test input, poll execution |

**Pattern**: One test per workflow; assert execution.state == "SUCCEEDED" and output matches expected.

### Cloud Scheduler

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest | Cron syntax validation | `croniter` library; assert next 5 runs are sane |
| Integration | pytest + manual | Trigger job in dev | `gcloud scheduler jobs run` → verify Pub/Sub message published |

**Pattern**: Unit test validates cron schedule; integration test validates job config (retry, deadline).

### GKE / Kubernetes

| Type | Tool | Target | Setup |
|------|------|--------|-------|
| Unit | pytest | Manifest schema (kubeconform) | `kubeconform --strict` on kustomize build |
| Integration | pytest | Local KinD or GKE cluster | Deploy to dev cluster, poll Deployment.status.ready |

**Pattern**: YAML validation in unit tests; integration tests verify Deployment readiness and Pod logs.

## Test Execution

```bash
# All tests
pytest -x tests/

# One service
pytest -x tests/bigquery/

# One file
pytest -x tests/bigquery/test_dedupe_sp.py

# One test
pytest -x tests/bigquery/test_dedupe_sp.py::test_sp_deduplicates_orders

# With emulator (Pub/Sub)
PUBSUB_EMULATOR_HOST=localhost:8085 pytest -x tests/pubsub/
```

## Coverage

Minimum 80% for `src/` code. Cloud Run handlers must have 100% line coverage (safety-critical).

```bash
pytest --cov=src --cov-report=html tests/
```

## One Assertion Per Test

✅ **Good**:
```python
def test_dedup_sp_keeps_latest_order():
    """Verify orders table dedup keeps latest by updated_at."""
    result = run_sp(orders=[
        {"order_id": 1, "updated_at": "2024-01-01"},
        {"order_id": 1, "updated_at": "2024-01-02"},  # newer
    ])
    assert len(result) == 1
    assert result[0]["updated_at"] == "2024-01-02"
```

❌ **Bad**:
```python
def test_dedup_sp():
    result = run_sp(...)
    assert len(result) == 1  # assertion 1
    assert result[0]["order_id"] == 1  # assertion 2
    assert result[0]["updated_at"] == "2024-01-02"  # assertion 3
```

Use `@pytest.mark.parametrize` for table-driven tests instead.
