# n8n Workflow Test Harness - Architectural Design Document

**Version:** 1.0  
**Date:** October 23, 2025  
**Project:** AI Cybersecurity Blog Generator - Test Automation Framework

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Architecture Principles](#architecture-principles)
4. [Component Architecture](#component-architecture)
5. [Data Architecture](#data-architecture)
6. [API Integration](#api-integration)
7. [Testing Strategy](#testing-strategy)
8. [Deployment Architecture](#deployment-architecture)
9. [Security Considerations](#security-considerations)
10. [Scalability & Performance](#scalability--performance)
11. [Implementation Roadmap](#implementation-roadmap)

---

## 1. Executive Summary

### Purpose
Design and implement a Python-based test automation framework for n8n workflows that enables comprehensive, repeatable, and maintainable testing of the AI Cybersecurity Blog Generator workflow.

### Key Objectives
- **Separation of Concerns**: Test logic separate from test data
- **Maintainability**: Easy to add/modify test cases
- **Remote Execution**: API-based testing independent of n8n internals
- **Comprehensive Coverage**: Unit, integration, and end-to-end tests
- **CI/CD Integration**: Automated testing in deployment pipelines

### Technology Stack
- **Language**: Python 3.9+
- **Testing Framework**: pytest
- **API Client**: requests
- **Data Storage**: JSON files (primary), Google Sheets (optional)
- **Reporting**: pytest-html, Allure
- **CI/CD**: GitHub Actions, GitLab CI, or Jenkins

---

## 2. System Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Test Harness System                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐      ┌──────────────┐                   │
│  │ Test Runner  │─────→│ Test Cases   │                   │
│  │  (pytest)    │      │  (Python)    │                   │
│  └──────┬───────┘      └──────────────┘                   │
│         │                                                  │
│         ↓                                                  │
│  ┌──────────────────────────────────────┐                │
│  │      Test Data Loader                │                │
│  │  ┌────────────┐    ┌──────────────┐ │                │
│  │  │ JSON Files │    │Google Sheets │ │                │
│  │  └────────────┘    └──────────────┘ │                │
│  └────────────┬─────────────────────────┘                │
│               │                                           │
│               ↓                                           │
│  ┌─────────────────────────────────────┐                │
│  │      n8n API Client                 │                │
│  │  - Execute Workflows                │                │
│  │  - Get Execution Results            │                │
│  │  - Manage Workflow State            │                │
│  └────────────┬────────────────────────┘                │
│               │                                           │
└───────────────┼───────────────────────────────────────────┘
                │
                │ HTTPS/REST API
                ↓
┌───────────────────────────────────────────────────────────┐
│                   n8n Instance                            │
│  ┌─────────────────────────────────────────────────────┐ │
│  │  AI Cybersecurity Blog Generator Workflow           │ │
│  │  - RSS Feed Read                                    │ │
│  │  - AI Classifier                                    │ │
│  │  - Blog Generator                                   │ │
│  │  - Google Sheets Output                             │ │
│  └─────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────┘
                │
                ↓
┌───────────────────────────────────────────────────────────┐
│              Test Results & Reporting                     │
│  - JUnit XML                                              │
│  - HTML Reports                                           │
│  - Allure Reports                                         │
│  - Slack/Email Notifications                              │
└───────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
1. pytest discovers test cases
   ↓
2. Test case loads test data from JSON/Sheets
   ↓
3. Test case calls n8n API Client
   ↓
4. API Client executes workflow with test data
   ↓
5. API Client polls for execution completion
   ↓
6. Validator analyzes execution results
   ↓
7. Assertions pass/fail
   ↓
8. Results written to report
```

---

## 3. Architecture Principles

### Design Principles

1. **API-First Design**
   - All interactions with n8n via REST API
   - No direct database access
   - Version-agnostic (works across n8n versions)

2. **Data-Driven Testing**
   - Test logic separated from test data
   - Easy to add new test cases without code changes
   - Support multiple data sources

3. **Idempotency**
   - Tests can run multiple times with same results
   - No side effects between test runs
   - Proper cleanup after each test

4. **Observability**
   - Detailed logging at each step
   - Execution traces saved
   - Easy debugging of failures

5. **Scalability**
   - Parallel test execution
   - Efficient API usage
   - Caching where appropriate

### Key Architectural Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Programming Language** | Python 3.9+ | Team expertise, rich testing ecosystem |
| **Testing Framework** | pytest | Industry standard, extensible, great plugins |
| **API Integration** | requests library | Simple, reliable, well-documented |
| **Primary Data Storage** | JSON files | Version control friendly, simple |
| **Secondary Data Storage** | Google Sheets | Non-technical user friendly |
| **Test Isolation** | API-based execution | Stable, remote-capable, version-agnostic |

---

## 4. Component Architecture

### 4.1 Core Components

#### A. Test Runner (`test_workflow.py`)
```python
"""
Main test suite containing all test cases.
Uses pytest for test discovery and execution.
"""

Responsibilities:
- Define test cases (functions starting with test_)
- Setup and teardown fixtures
- Coordinate test execution
- Assert expected vs actual results

Dependencies:
- pytest
- test_data_loader
- n8n_client
- validators
```

#### B. n8n API Client (`n8n_client.py`)
```python
"""
Abstraction layer for n8n REST API.
Handles all communication with n8n instance.
"""

Classes:
- N8nClient: Main API client
- WorkflowExecutor: Execute workflows
- ExecutionMonitor: Poll execution status
- WorkflowManager: CRUD operations on workflows

Key Methods:
- execute_workflow(workflow_id, input_data)
- get_execution_status(execution_id)
- get_execution_results(execution_id)
- wait_for_completion(execution_id, timeout)

Error Handling:
- Retry logic for transient failures
- Timeout handling
- API rate limiting
```

#### C. Test Data Loader (`test_data_loader.py`)
```python
"""
Loads test data from various sources.
Provides unified interface regardless of source.
"""

Classes:
- TestDataLoader: Abstract base class
- JsonTestDataLoader: Load from JSON files
- GoogleSheetsLoader: Load from Google Sheets
- TestCase: Data model for test cases

Key Methods:
- load_test_cases() -> List[TestCase]
- load_test_data(test_id) -> Dict
- validate_test_data(data) -> bool
```

#### D. Validators (`validators.py`)
```python
"""
Validates workflow execution results.
Contains assertion logic for different validation types.
"""

Classes:
- WorkflowValidator: Base validator
- ClassificationValidator: Validate AI classification
- BlogGenerationValidator: Validate blog posts
- OutputValidator: Validate final outputs
- EmailValidator: Validate notifications

Key Methods:
- validate_classification(result, expected)
- validate_blog_quality(blog_post, criteria)
- validate_sheets_output(result, expected)
- validate_email_sent(result, email_type)
```

#### E. Configuration (`config.py`)
```python
"""
Centralized configuration management.
Supports multiple environments.
"""

Configuration Items:
- n8n instance URL
- API credentials
- Test data paths
- Timeout settings
- Retry policies
- Environment-specific settings
```

#### F. Utilities (`utils.py`)
```python
"""
Shared utility functions.
"""

Functions:
- setup_logging()
- generate_test_report()
- cleanup_test_data()
- format_execution_time()
- send_notification()
```

### 4.2 Component Dependencies

```
test_workflow.py
├── n8n_client.py
│   └── requests
├── test_data_loader.py
│   ├── json (stdlib)
│   └── gspread (optional)
├── validators.py
│   └── pydantic
├── config.py
│   └── python-dotenv
└── utils.py
    └── logging
```

---

## 5. Data Architecture

### 5.1 Test Data Storage

#### Primary: JSON Files

**Directory Structure:**
```
test_harness/
└── test_data/
    ├── test_cases.json           # Master list of test cases
    ├── scenarios/
    │   ├── tc001_all_relevant.json
    │   ├── tc002_mixed_articles.json
    │   ├── tc003_no_relevant.json
    │   ├── tc004_edge_cases.json
    │   └── tc005_error_handling.json
    └── expected_results/
        ├── tc001_expected.json
        ├── tc002_expected.json
        └── ...
```

#### Test Cases Schema (`test_cases.json`)

```json
{
  "version": "1.0",
  "test_suite": "AI Cybersecurity Blog Generator",
  "test_cases": [
    {
      "id": "TC001",
      "name": "All Relevant Articles",
      "description": "Test with 3 articles all about AI+Security",
      "category": "positive",
      "priority": "high",
      "enabled": true,
      "data_file": "scenarios/tc001_all_relevant.json",
      "expected_results_file": "expected_results/tc001_expected.json",
      "tags": ["classification", "happy-path"],
      "timeout": 60,
      "retry_on_failure": false
    }
  ]
}
```

#### Test Data Schema (e.g., `tc001_all_relevant.json`)

```json
{
  "test_id": "TC001",
  "workflow_id": "P5oJkVdvIewGSMWk",
  "input_data": {
    "RSS Feed Read": [
      {
        "json": {
          "title": "Cursor IDE Vulnerabilities",
          "contentSnippet": "AI-powered code editors contain security flaws",
          "link": "https://example.com/article1",
          "pubDate": "2025-10-22T10:00:00.000Z",
          "creator": "Security Researcher"
        }
      },
      {
        "json": {
          "title": "ChatGPT Jailbreak Discovery",
          "contentSnippet": "New technique bypasses AI safety filters",
          "link": "https://example.com/article2",
          "pubDate": "2025-10-22T11:00:00.000Z",
          "creator": "AI Researcher"
        }
      },
      {
        "json": {
          "title": "GitHub Copilot Data Leak",
          "contentSnippet": "AI coding assistant leaks sensitive training data",
          "link": "https://example.com/article3",
          "pubDate": "2025-10-22T12:00:00.000Z",
          "creator": "Privacy Researcher"
        }
      }
    ]
  },
  "metadata": {
    "created_by": "Test Engineer",
    "created_date": "2025-10-22",
    "notes": "Tests happy path with all articles AI+security related"
  }
}
```

#### Expected Results Schema (`tc001_expected.json`)

```json
{
  "test_id": "TC001",
  "expectations": {
    "execution_status": "success",
    "ai_classification": {
      "relevant_count": 3,
      "irrelevant_count": 0,
      "min_confidence": 0.8
    },
    "filtered_articles": {
      "count": 3,
      "limit_applied": true
    },
    "blog_generation": {
      "count": 3,
      "min_length_chars": 500,
      "required_sections": ["TITLE:", "SOURCE:"],
      "quality_checks": {
        "has_title": true,
        "has_body": true,
        "has_source": true
      }
    },
    "google_sheets": {
      "rows_added": 3,
      "columns_populated": ["date", "sourceTitle", "sourceUrl", "blogPost", "status"]
    },
    "email_notifications": {
      "success_email_sent": true,
      "failure_email_sent": false,
      "no_articles_email_sent": false
    },
    "performance": {
      "max_execution_time_seconds": 60
    }
  }
}
```

### 5.2 Secondary Storage: Google Sheets (Optional)

**Sheet: "Test_Cases"**
| id | name | category | enabled | data_file | expected_relevant | expected_blogs |
|----|------|----------|---------|-----------|-------------------|----------------|
| TC001 | All Relevant | positive | TRUE | tc001_all_relevant.json | 3 | 3 |
| TC002 | Mixed Articles | positive | TRUE | tc002_mixed.json | 2 | 2 |

**Sheet: "Test_Results"**
| test_id | run_id | timestamp | status | duration_ms | relevant_found | blogs_created | errors |
|---------|--------|-----------|--------|-------------|----------------|---------------|--------|
| TC001 | run_123 | 2025-10-22 14:30 | PASS | 45000 | 3 | 3 | |
| TC002 | run_124 | 2025-10-22 14:31 | PASS | 42000 | 2 | 2 | |

### 5.3 Test Results Storage

**JUnit XML Format** (for CI/CD integration)
```xml
<?xml version="1.0" encoding="utf-8"?>
<testsuites>
  <testsuite name="AI Blog Generator Tests" tests="5" failures="0" errors="0" time="120.5">
    <testcase classname="test_workflow" name="test_all_relevant_articles" time="45.2">
    </testcase>
  </testsuite>
</testsuites>
```

**JSON Format** (for detailed analysis)
```json
{
  "test_run_id": "run_20251022_143000",
  "timestamp": "2025-10-22T14:30:00Z",
  "environment": "staging",
  "results": [
    {
      "test_id": "TC001",
      "status": "passed",
      "duration_ms": 45200,
      "assertions": {
        "total": 15,
        "passed": 15,
        "failed": 0
      }
    }
  ]
}
```

---

## 6. API Integration

### 6.1 n8n REST API Endpoints

#### Authentication
```
Method: API Key (X-N8N-API-KEY header)
Format: Bearer token
Storage: Environment variable N8N_API_KEY
```

#### Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/workflows/:id` | GET | Get workflow details |
| `/api/v1/workflows/:id/execute` | POST | Execute workflow |
| `/api/v1/executions/:id` | GET | Get execution status |
| `/api/v1/executions` | GET | List executions |

### 6.2 Workflow Execution Flow

```python
# 1. Execute workflow with pinned data
response = client.post(
    f"{base_url}/api/v1/workflows/{workflow_id}/execute",
    headers={"X-N8N-API-KEY": api_key},
    json={"pinData": test_data}
)
execution_id = response.json()["data"]["executionId"]

# 2. Poll for completion
while True:
    status = client.get(
        f"{base_url}/api/v1/executions/{execution_id}",
        headers={"X-N8N-API-KEY": api_key}
    )
    if status.json()["finished"]:
        break
    time.sleep(2)

# 3. Get results
results = client.get(
    f"{base_url}/api/v1/executions/{execution_id}",
    headers={"X-N8N-API-KEY": api_key}
)
```

### 6.3 Error Handling Strategy

```python
class N8nAPIError(Exception):
    """Base exception for n8n API errors"""
    pass

class WorkflowExecutionError(N8nAPIError):
    """Workflow execution failed"""
    pass

class TimeoutError(N8nAPIError):
    """Execution timeout"""
    pass

class AuthenticationError(N8nAPIError):
    """Invalid API key"""
    pass

# Retry decorator for transient failures
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.exceptions.RequestException)
)
def execute_workflow(workflow_id, data):
    # API call here
    pass
```

### 6.4 Rate Limiting

```python
from ratelimit import limits, sleep_and_retry

# Limit to 10 requests per minute
@sleep_and_retry
@limits(calls=10, period=60)
def api_call(endpoint):
    return requests.get(endpoint)
```

---

## 7. Testing Strategy

### 7.1 Test Pyramid

```
         /\
        /E2E\         ← 10% (Full workflow tests)
       /------\
      /  INT   \      ← 30% (API integration tests)
     /----------\
    /   UNIT     \    ← 60% (Component unit tests)
   /--------------\
```

### 7.2 Test Categories

#### Unit Tests
```python
# Test individual components in isolation
def test_json_loader_valid_file():
    """Test JSON loader with valid test data file"""
    loader = JsonTestDataLoader("test_data/scenarios/tc001.json")
    data = loader.load()
    assert data is not None
    assert "input_data" in data

def test_validator_classification():
    """Test classification validator logic"""
    validator = ClassificationValidator()
    result = {"relevant": True, "confidence": 0.95}
    assert validator.validate(result, expected_relevant=True)
```

#### Integration Tests
```python
# Test n8n API integration
def test_workflow_execution_api():
    """Test workflow execution via API"""
    client = N8nClient(base_url, api_key)
    execution_id = client.execute_workflow(workflow_id, test_data)
    assert execution_id is not None
    
    result = client.wait_for_completion(execution_id, timeout=60)
    assert result["finished"] == True
```

#### End-to-End Tests
```python
# Test complete workflow scenarios
def test_all_relevant_articles_e2e():
    """Test complete workflow with all AI+Security articles"""
    # Load test case
    test_case = loader.load_test_case("TC001")
    
    # Execute workflow
    execution_id = client.execute_workflow(
        workflow_id=test_case.workflow_id,
        input_data=test_case.input_data
    )
    
    # Wait for completion
    result = client.wait_for_completion(execution_id)
    
    # Validate all aspects
    assert validator.validate_classification(result, expected=3)
    assert validator.validate_blog_generation(result, count=3)
    assert validator.validate_sheets_output(result, rows=3)
    assert validator.validate_email_sent(result, type="success")
```

### 7.3 Test Cases

#### Positive Test Cases
- **TC001**: All Relevant Articles (3 AI+Security articles)
- **TC002**: Mixed Articles (2 relevant, 3 irrelevant)
- **TC003**: Minimum Relevant (1 article passes filter)
- **TC004**: Maximum Articles (10 articles, limit to 3)

#### Negative Test Cases
- **TC010**: No Relevant Articles (all filtered out)
- **TC011**: Empty RSS Feed (no articles)
- **TC012**: Malformed RSS Data (invalid JSON)
- **TC013**: Invalid Article URLs (404 errors)

#### Edge Cases
- **TC020**: Special Characters in Titles
- **TC021**: Very Long Articles (>10,000 words)
- **TC022**: Non-English Content
- **TC023**: Duplicate Articles

#### Performance Tests
- **TC030**: Large Batch (100 articles)
- **TC031**: Concurrent Executions (5 parallel)
- **TC032**: Timeout Handling

#### Error Recovery Tests
- **TC040**: API Rate Limit Hit
- **TC041**: Network Timeout
- **TC042**: AI API Failure
- **TC043**: Google Sheets Quota Exceeded

### 7.4 Test Data Management

```python
# Fixture for test data
@pytest.fixture
def test_data_loader():
    return JsonTestDataLoader("test_data/test_cases.json")

@pytest.fixture
def n8n_client():
    return N8nClient(
        base_url=os.getenv("N8N_BASE_URL"),
        api_key=os.getenv("N8N_API_KEY")
    )

@pytest.fixture(autouse=True)
def cleanup():
    """Cleanup after each test"""
    yield
    # Cleanup code here (delete test executions, etc.)
```

---

## 8. Deployment Architecture

### 8.1 Environment Setup

```
Environments:
1. Development  - Local n8n instance
2. Staging      - Shared staging n8n instance
3. Production   - Production n8n instance (read-only tests)
```

### 8.2 CI/CD Pipeline

```yaml
# .github/workflows/test.yml
name: n8n Workflow Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      env:
        N8N_BASE_URL: ${{ secrets.N8N_BASE_URL }}
        N8N_API_KEY: ${{ secrets.N8N_API_KEY }}
      run: |
        pytest test_workflow.py -v --html=report.html --self-contained-html
    
    - name: Upload test results
      if: always()
      uses: actions/upload-artifact@v2
      with:
        name: test-results
        path: report.html
    
    - name: Notify on failure
      if: failure()
      uses: 8398a7/action-slack@v3
      with:
        status: ${{ job.status }}
        text: 'n8n workflow tests failed!'
        webhook_url: ${{ secrets.SLACK_WEBHOOK }}
```

### 8.3 Local Development Setup

```bash
# 1. Clone repository
git clone https://github.com/your-org/n8n-test-harness.git
cd n8n-test-harness

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your n8n instance details

# 5. Run tests
pytest test_workflow.py -v

# 6. Generate HTML report
pytest test_workflow.py --html=report.html --self-contained-html
```

### 8.4 Docker Support

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["pytest", "test_workflow.py", "-v"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  test-harness:
    build: .
    environment:
      - N8N_BASE_URL=${N8N_BASE_URL}
      - N8N_API_KEY=${N8N_API_KEY}
    volumes:
      - ./test_data:/app/test_data
      - ./reports:/app/reports
```

---

## 9. Security Considerations

### 9.1 Secrets Management

```python
# Use environment variables for sensitive data
import os
from dotenv import load_dotenv

load_dotenv()

N8N_API_KEY = os.getenv("N8N_API_KEY")
GOOGLE_SHEETS_CREDENTIALS = os.getenv("GOOGLE_SHEETS_CREDENTIALS")

# Never commit:
# - .env files
# - API keys
# - Credentials
```

### 9.2 API Key Rotation

```python
# Support multiple API keys for rotation
API_KEYS = [
    os.getenv("N8N_API_KEY_PRIMARY"),
    os.getenv("N8N_API_KEY_SECONDARY")
]

def get_valid_api_key():
    """Try API keys in order until one works"""
    for key in API_KEYS:
        if test_api_key(key):
            return key
    raise AuthenticationError("No valid API keys")
```

### 9.3 Access Control

```
Permissions required:
- n8n API: Execute workflows, read executions
- Google Sheets: Read/write test data sheets
- Slack/Email: Send notifications

Principle of least privilege:
- Test harness should NOT have:
  - Workflow modification permissions
  - User management permissions
  - System configuration access
```

### 9.4 Data Privacy

```python
# Sanitize test data
def sanitize_test_data(data):
    """Remove sensitive information from test data"""
    # Remove real email addresses
    # Remove API keys
    # Remove PII
    return sanitized_data

# Don't log sensitive data
logger.info(f"Executing workflow {workflow_id}")  # ✓
logger.info(f"API key: {api_key}")  # ✗
```

---

## 10. Scalability & Performance

### 10.1 Parallel Execution

```python
# pytest-xdist for parallel test execution
# Run 4 tests in parallel
pytest test_workflow.py -n 4

# Ensure tests are independent
@pytest.mark.parametrize("test_case_id", [
    "TC001", "TC002", "TC003", "TC004"
])
def test_workflow_execution(test_case_id):
    # Each test runs independently
    pass
```

### 10.2 Caching

```python
# Cache test data to avoid repeated file reads
from functools import lru_cache

@lru_cache(maxsize=128)
def load_test_case(test_id: str) -> TestCase:
    """Load and cache test case"""
    return loader.load(test_id)
```

### 10.3 Performance Monitoring

```python
import time
from contextlib import contextmanager

@contextmanager
def timer(name):
    """Context manager for timing operations"""
    start = time.time()
    yield
    duration = time.time() - start
    logger.info(f"{name} took {duration:.2f}s")

# Usage
with timer("Workflow execution"):
    result = client.execute_workflow(workflow_id, data)
```

### 10.4 Resource Optimization

```python
# Limit concurrent API calls
from concurrent.futures import ThreadPoolExecutor

MAX_CONCURRENT_REQUESTS = 5

with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_REQUESTS) as executor:
    futures = [
        executor.submit(execute_test, test_case)
        for test_case in test_cases
    ]
```

---

## 11. Implementation Roadmap

### Phase 1: Foundation (Week 1-2)
- [ ] Set up project structure
- [ ] Implement n8n API client
- [ ] Create test data schemas
- [ ] Implement JSON test data loader
- [ ] Set up pytest framework
- [ ] Create basic validators

### Phase 2: Core Testing (Week 3-4)
- [ ] Implement positive test cases (TC001-TC004)
- [ ] Implement negative test cases (TC010-TC013)
- [ ] Add assertion library
- [ ] Create test fixtures
- [ ] Implement logging and reporting

### Phase 3: Advanced Features (Week 5-6)
- [ ] Add Google Sheets integration (optional)
- [ ] Implement edge case tests (TC020-TC023)
- [ ] Add performance tests (TC030-TC032)
- [ ] Add error recovery tests (TC040-TC043)
- [ ] Implement parallel execution

### Phase 4: CI/CD Integration (Week 7-8)
- [ ] Set up GitHub Actions workflow
- [ ] Configure environment-specific testing
- [ ] Implement test result notifications
- [ ] Add test coverage reporting
- [ ] Create documentation

### Phase 5: Optimization (Week 9-10)
- [ ] Performance tuning
- [ ] Add caching mechanisms
- [ ] Implement retry strategies
- [ ] Add monitoring and alerting
- [ ] User acceptance testing

---

## Appendices

### A. File Structure

```
n8n-test-harness/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── pytest.ini
├── setup.py
│
├── src/
│   ├── __init__.py
│   ├── n8n_client.py
│   ├── test_data_loader.py
│   ├── validators.py
│   ├── config.py
│   └── utils.py
│
├── tests/
│   ├── __init__.py
│   ├── test_workflow.py
│   ├── test_n8n_client.py
│   ├── test_validators.py
│   └── conftest.py
│
├── test_data/
│   ├── test_cases.json
│   ├── scenarios/
│   │   ├── tc001_all_relevant.json
│   │   ├── tc002_mixed.json
│   │   └── ...
│   └── expected_results/
│       ├── tc001_expected.json
│       └── ...
│
├── reports/
│   ├── .gitkeep
│   └── (generated reports)
│
├── docs/
│   ├── ARCHITECTURE.md (this document)
│   ├── USER_GUIDE.md
│   └── API_REFERENCE.md
│
└── .github/
    └── workflows/
        └── test.yml
```

### B. Technology Requirements

```txt
# requirements.txt
pytest>=7.4.0
pytest-html>=3.2.0
pytest-xdist>=3.3.0  # Parallel execution
requests>=2.31.0
python-dotenv>=1.0.0
pydantic>=2.0.0
tenacity>=8.2.0  # Retry logic
ratelimit>=2.2.1
gspread>=5.10.0  # Optional: Google Sheets
oauth2client>=4.1.3  # Optional: Google Sheets
allure-pytest>=2.13.0  # Optional: Allure reports
```

### C. Configuration Template

```bash
# .env.example
# n8n Configuration
N8N_BASE_URL=http://localhost:5678
N8N_API_KEY=your-api-key-here

# Workflow Configuration
WORKFLOW_ID=P5oJkVdvIewGSMWk

# Test Configuration
TEST_DATA_PATH=./test_data
TEST_RESULTS_PATH=./reports
LOG_LEVEL=INFO

# Optional: Google Sheets
GOOGLE_SHEETS_ENABLED=false
GOOGLE_SHEETS_CREDENTIALS_PATH=./credentials.json
TEST_CASES_SHEET_ID=your-sheet-id

# Optional: Notifications
SLACK_WEBHOOK_URL=
EMAIL_NOTIFICATIONS_ENABLED=false
```

### D. Key Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Test Coverage | >80% | Code paths tested |
| Test Execution Time | <5 min | Full suite runtime |
| Test Reliability | >95% | Pass rate without flakiness |
| API Response Time | <2s | Average API call duration |
| False Positive Rate | <5% | Tests failing incorrectly |

---

## Document Control

**Version History:**

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-10-23 | Test Architect | Initial architecture document |

**Review & Approval:**

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Technical Lead | | | |
| QA Lead | | | |
| DevOps Lead | | | |

**Next Review Date:** 2025-11-23

---

*End of Document*