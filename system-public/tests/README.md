# Test Suite

## Status

This directory holds the agent/orchestrator tests (`test_agents.py`) and shared fixtures (`conftest.py`).

The earlier constitutional-layer and policy-engine tests were removed from the public base because they no longer matched the shipped code (their expectations had drifted from the layer and policy APIs). Add tests for those modules against the current API when you adopt them.

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run a specific test file
pytest tests/test_agents.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## Writing New Tests

- Put shared fixtures in `conftest.py`.
- Test behaviour through the public API of each module, not private details.
- Keep one test file per module (`test_<module>.py`).
