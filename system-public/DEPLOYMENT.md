# Deployment Guide

This guide covers deployment options for the Jengo Business Public System.

> Note: this guide is a generic template. The commands that use `docker-compose.prod.yml`, `.env.production`, a health endpoint, Prometheus or nginx show how you could set things up; those files are not shipped in this tree. The shipped pieces are `Dockerfile`, `docker-compose.yml`, `Makefile`, `.env.example` and `deployment/docker/`.

## Table of Contents

- [Quick Start](#quick-start)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Configuration](#configuration)
- [Monitoring](#monitoring)

## Quick Start

### Prerequisites

- Python 3.10+
- pip
- (Optional) Docker & Docker Compose

### Installation

```bash
# Clone your copy of the repository and enter the system-public folder
git clone <your-clone-url>
cd <repo>/system-public

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .

# Run demos
python -m src.constitutional
python -m src.policy
python -m src.agents
```

## Local Development

### Setup Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install with dev dependencies
pip install -e .[dev]
```

### Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit configuration
nano .env
```

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific module
pytest tests/test_agents.py -v
```

### Code Quality

```bash
# Format code
make format

# Run linters
make lint

# Type checking
make type-check

# Run all checks
make check-all
```

## Docker Deployment

### Build Image

```bash
# Build image
docker-compose build

# Or use Make
make docker-build
```

### Run Demos

```bash
# Constitutional AI demo
docker-compose run --rm demo-constitutional

# Policy Engine demo
docker-compose run --rm demo-policy

# Agent Orchestrator demo
docker-compose run --rm demo-agents
```

### Run Tests

```bash
# Run test suite in Docker
docker-compose run --rm jengo

# Or use Make
make docker-test
```

### Development Shell

```bash
# Open interactive shell
docker-compose run --rm dev-shell

# Or use Make
make docker-shell
```

## Production Deployment

### Docker Production Build

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  jengo:
    build:
      context: .
      dockerfile: Dockerfile
    restart: unless-stopped
    environment:
      - JENGO_ENV=production
      - LOG_LEVEL=WARNING
    volumes:
      - ./policies:/app/policies:ro
      - ./logs:/app/logs
    # Add resource limits
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

Deploy:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Variables

Production environment variables (`.env.production`):

```bash
JENGO_ENV=production
LOG_LEVEL=WARNING
LOG_FORMAT=json

# Security
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=api.jengo.example.com

# Constitutional AI (production thresholds)
CONSTITUTIONAL_L1_THRESHOLD=0.75
CONSTITUTIONAL_L2_THRESHOLD=0.70
CONSTITUTIONAL_L3_THRESHOLD=0.65

# Agent settings
AGENT_DEFAULT_TIMEOUT=120
AGENT_MAX_RETRIES=5
```

## Configuration

### Constitutional AI

Configure thresholds in `.env`:

```bash
# Layer thresholds (0.0 - 1.0)
CONSTITUTIONAL_L1_THRESHOLD=0.7   # Rational layer
CONSTITUTIONAL_L2_THRESHOLD=0.6   # Empathic layer (THE BRAKE)
CONSTITUTIONAL_L3_THRESHOLD=0.6   # Social layer

# Layer weights (should sum to 1.0)
CONSTITUTIONAL_L1_WEIGHT=0.3      # Rational weight
CONSTITUTIONAL_L2_WEIGHT=0.4      # Empathic weight (highest)
CONSTITUTIONAL_L3_WEIGHT=0.3      # Social weight
```

### Policy Engine

Configure policy directory:

```bash
POLICY_DIR=./policies
POLICY_CACHE_ENABLED=true
POLICY_CACHE_TTL=3600
```

### Agent Orchestrator

Configure agent behavior:

```bash
AGENT_DEFAULT_TIMEOUT=60          # Timeout in seconds
AGENT_MAX_RETRIES=3               # Max retry attempts
AGENT_RETRY_BACKOFF_BASE=2        # Exponential backoff base
```

## Monitoring

### Logging

Logs are written to:
- Console (stdout/stderr)
- File (if LOG_FILE is set)
- JSON format in production

Example log configuration:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Health Checks

Add health check endpoint:

```python
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'constitutional_ai': '<status>',
        'policy_engine': '<status>',
        'agent_orchestrator': '<status>'
    })
```

### Metrics

Monitor key metrics:
- Constitutional AI evaluation latency
- Policy evaluation latency
- Agent execution success rate
- Task completion rate
- Mesa-optimizer detection rate

Example with Prometheus:

```python
from prometheus_client import Counter, Histogram

constitutional_evaluations = Counter(
    'constitutional_evaluations_total',
    'Total constitutional AI evaluations'
)

evaluation_latency = Histogram(
    'evaluation_latency_seconds',
    'Constitutional AI evaluation latency'
)
```

## Troubleshooting

### Common Issues

**Issue: Import errors**
```bash
# Set PYTHONPATH
export PYTHONPATH=/path/to/system-public
```

**Issue: Docker build fails**
```bash
# Clean Docker cache
docker system prune -a
docker-compose build --no-cache
```

### Support

- Documentation: `docs/` in this folder
- Issues: the issue tracker of the repository you cloned

## Security

### Best Practices

1. **Never commit sensitive data**
   - Use `.env` files (not tracked by git)
   - Use secrets management (Vault, AWS Secrets Manager)

2. **Use non-root users in Docker**
   - Already configured in Dockerfile

3. **Limit resource usage**
   - Set CPU/memory limits in production

4. **Regular updates**
   - Keep dependencies updated
   - Run `pip list --outdated`

### Secrets Management

Example with AWS Secrets Manager:

```python
import boto3
import json

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])
```

## Scaling

### Horizontal Scaling

The system is stateless and can be scaled horizontally:

```bash
# Docker Compose
docker-compose up --scale jengo=3
```

### Load Balancing

Use nginx or cloud load balancer:

```nginx
upstream jengo_backend {
    server jengo-1:8000;
    server jengo-2:8000;
    server jengo-3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://jengo_backend;
    }
}
```

## Backup and Recovery

### Configuration Backup

```bash
# Backup policies and configuration
tar -czf backup-$(date +%Y%m%d).tar.gz policies/ .env
```

### Disaster Recovery

1. Restore from backup
2. Verify configuration
3. Run health checks
4. Monitor logs


