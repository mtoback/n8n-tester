"""
Configuration Management for n8n Workflow Test Harness
======================================================

This module handles all configuration loading and validation.
It reads from environment variables and provides a centralized
configuration object for the entire test suite.

Author: Test Harness Team
Created: 2025-10-23
"""

import os
from pathlib import Path
from typing import Optional
from enum import Enum

from dotenv import load_dotenv
from pydantic import BaseModel, Field, validator, HttpUrl


class Environment(str, Enum):
    """Environment types"""
    LOCAL = "local"
    DEV = "dev"
    STAGING = "staging"
    PRODUCTION = "production"


class LogLevel(str, Enum):
    """Logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogFormat(str, Enum):
    """Log output formats"""
    JSON = "json"
    TEXT = "text"


class N8nConfig(BaseModel):
    """n8n instance configuration"""

    base_url: HttpUrl = Field(
        ...,
        description="n8n instance base URL (without trailing slash)"
    )
    api_key: str = Field(
        ...,
        min_length=1,
        description="n8n API key for authentication"
    )

    # pylint: disable=no-self-argument
    @validator('base_url')
    def remove_trailing_slash(cls, v):
        """Ensure base URL has no trailing slash"""
        url_str = str(v)
        return url_str.rstrip('/')


class WorkflowConfig(BaseModel):
    """Workflow configuration"""

    workflow_id: str = Field(
        ...,
        min_length=1,
        description="Main workflow ID to test"
    )
    workflow_name: str = Field(
        default="Test Workflow",
        description="Workflow name for reporting"
    )


class TestConfig(BaseModel):
    """Test execution configuration"""

    test_data_path: Path = Field(
        default=Path("./test_data"),
        description="Path to test data directory"
    )
    test_results_path: Path = Field(
        default=Path("./reports"),
        description="Path to store test results and reports"
    )
    test_timeout: int = Field(
        default=60,
        ge=1,
        le=3600,
        description="Test execution timeout in seconds"
    )
    parallel_execution: bool = Field(
        default=False,
        description="Enable parallel test execution"
    )
    parallel_workers: int = Field(
        default=4,
        ge=1,
        le=16,
        description="Number of parallel workers"
    )

    # pylint: disable=no-self-argument
    @validator('test_data_path', 'test_results_path')
    def validate_path(cls, v):
        """Ensure paths are Path objects"""
        if isinstance(v, str):
            return Path(v)
        return v


class LoggingConfig(BaseModel):
    """Logging configuration"""

    log_level: LogLevel = Field(
        default=LogLevel.INFO,
        description="Logging level"
    )
    log_format: LogFormat = Field(
        default=LogFormat.TEXT,
        description="Log output format"
    )
    log_colored: bool = Field(
        default=True,
        description="Enable colored console logs"
    )
    log_file: Optional[Path] = Field(
        default=None,
        description="Log file path (None to disable file logging)"
    )

    # pylint: disable=no-self-argument
    @validator('log_file')
    def validate_log_file(cls, v):
        """Ensure log file path is Path object or None"""
        if v is not None and isinstance(v, str):
            if v.strip():  # Non-empty string
                return Path(v)
            return None
        return v


class RetryConfig(BaseModel):
    """Retry and error handling configuration"""

    max_retry_attempts: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Maximum retry attempts for API calls"
    )
    retry_wait_seconds: int = Field(
        default=2,
        ge=1,
        le=60,
        description="Wait time between retries in seconds"
    )
    retry_exponential_backoff: bool = Field(
        default=True,
        description="Enable exponential backoff for retries"
    )


class GoogleSheetsConfig(BaseModel):
    """Google Sheets integration configuration"""

    enabled: bool = Field(
        default=False,
        description="Enable Google Sheets for test data"
    )
    credentials_path: Optional[Path] = Field(
        default=None,
        description="Path to Google service account credentials JSON"
    )
    test_cases_sheet_id: Optional[str] = Field(
        default=None,
        description="Google Sheet ID for test cases"
    )
    test_results_sheet_id: Optional[str] = Field(
        default=None,
        description="Google Sheet ID for test results"
    )

    # pylint: disable=no-self-argument
    @validator('credentials_path')
    def validate_credentials_path(cls, v):
        """Ensure credentials path is Path object or None"""
        if v is not None and isinstance(v, str):
            return Path(v)
        return v

    # pylint: disable=no-self-argument
    @validator('test_cases_sheet_id', 'test_results_sheet_id')
    def validate_sheet_id(cls, v, values):
        """Validate sheet IDs when Google Sheets is enabled"""
        if values.get('enabled') and not v:
            raise ValueError("Sheet ID required when Google Sheets is enabled")
        return v


class NotificationConfig(BaseModel):
    """Notification configuration"""

    slack_enabled: bool = Field(default=False)
    slack_webhook_url: Optional[str] = Field(default=None)

    email_enabled: bool = Field(default=False)
    email_smtp_host: Optional[str] = Field(default=None)
    email_smtp_port: Optional[int] = Field(default=587)
    email_from: Optional[str] = Field(default=None)
    email_to: Optional[str] = Field(default=None)
    email_password: Optional[str] = Field(default=None)

    # pylint: disable=no-self-argument
    @validator('slack_webhook_url')
    def validate_slack_webhook(cls, v, values):
        """Validate Slack webhook when Slack is enabled"""
        if values.get('slack_enabled') and not v:
            raise ValueError("Slack webhook URL required when Slack is enabled")
        return v

    # pylint: disable=no-self-argument
    @validator('email_smtp_host', 'email_from', 'email_to')
    def validate_email_config(cls, v, values, field):
        """Validate email config when email is enabled"""
        if values.get('email_enabled') and not v:
            raise ValueError(f"{field.name} required when email is enabled")
        return v


class CICDConfig(BaseModel):
    """CI/CD integration configuration"""

    environment: Environment = Field(
        default=Environment.LOCAL,
        description="Current environment"
    )
    ci_mode: bool = Field(
        default=False,
        description="CI mode (less verbose output)"
    )
    fail_fast: bool = Field(
        default=False,
        description="Stop on first failure"
    )


class PerformanceConfig(BaseModel):
    """Performance and monitoring configuration"""

    performance_metrics: bool = Field(
        default=False,
        description="Enable performance metrics collection"
    )
    api_rate_limit: int = Field(
        default=60,
        ge=1,
        le=1000,
        description="API rate limit (requests per minute)"
    )
    enable_caching: bool = Field(
        default=False,
        description="Enable request/response caching"
    )


class AdvancedConfig(BaseModel):
    """Advanced features configuration"""

    save_execution_data: bool = Field(
        default=True,
        description="Save execution data for debugging"
    )
    save_screenshots: bool = Field(
        default=False,
        description="Save screenshots on failure"
    )
    sanitize_test_data: bool = Field(
        default=True,
        description="Remove sensitive data from logs"
    )


class Config(BaseModel):
    """Main configuration object"""

    # Sub-configurations
    n8n: N8nConfig
    workflow: WorkflowConfig
    test: TestConfig = Field(default_factory=TestConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    retry: RetryConfig = Field(default_factory=RetryConfig)
    google_sheets: GoogleSheetsConfig = Field(default_factory=GoogleSheetsConfig)
    notifications: NotificationConfig = Field(default_factory=NotificationConfig)
    cicd: CICDConfig = Field(default_factory=CICDConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    advanced: AdvancedConfig = Field(default_factory=AdvancedConfig)

    class Config:
        """Pydantic configuration"""
        validate_assignment = True
        use_enum_values = True


def load_config(env_file: Optional[Path] = None) -> Config:
    """
    Load configuration from environment variables.
    
    Args:
        env_file: Optional path to .env file. If None, looks for .env in current directory.
    
    Returns:
        Config: Validated configuration object
    
    Raises:
        ValueError: If required configuration is missing or invalid
    
    Example:
        >>> config = load_config()
        >>> print(config.n8n.base_url)
        http://localhost:5678
    """

    # Load environment variables from .env file
    if env_file is None:
        env_file = Path(".env")

    if env_file.exists():
        load_dotenv(env_file)

    # Helper function to get environment variable with default
    def get_env(key: str, default: Optional[str] = None, required: bool = False) -> Optional[str]:
        value = os.getenv(key, default)
        if required and not value:
            raise ValueError(f"Required environment variable {key} is not set")
        return value

    # Helper function to get boolean from environment
    def get_bool(key: str, default: bool = False) -> bool:
        value = os.getenv(key, str(default)).lower()
        return value in ('true', '1', 'yes', 'on')

    # Helper function to get int from environment
    def get_int(key: str, default: int) -> int:
        value = os.getenv(key)
        if value is None:
            return default
        try:
            return int(value)
        except ValueError:
            return default

    # Build configuration dictionary
    config_dict = {
        "n8n": {
            "base_url": get_env("N8N_BASE_URL", required=True),
            "api_key": get_env("N8N_API_KEY", required=True),
        },
        "workflow": {
            "workflow_id": get_env("WORKFLOW_ID", required=True),
            "workflow_name": get_env("WORKFLOW_NAME", "Test Workflow"),
        },
        "test": {
            "test_data_path": get_env("TEST_DATA_PATH", "./test_data"),
            "test_results_path": get_env("TEST_RESULTS_PATH", "./reports"),
            "test_timeout": get_int("TEST_TIMEOUT", 60),
            "parallel_execution": get_bool("PARALLEL_EXECUTION", False),
            "parallel_workers": get_int("PARALLEL_WORKERS", 4),
        },
        "logging": {
            "log_level": get_env("LOG_LEVEL", "INFO"),
            "log_format": get_env("LOG_FORMAT", "text"),
            "log_colored": get_bool("LOG_COLORED", True),
            "log_file": get_env("LOG_FILE"),
        },
        "retry": {
            "max_retry_attempts": get_int("MAX_RETRY_ATTEMPTS", 3),
            "retry_wait_seconds": get_int("RETRY_WAIT_SECONDS", 2),
            "retry_exponential_backoff": get_bool("RETRY_EXPONENTIAL_BACKOFF", True),
        },
        "google_sheets": {
            "enabled": get_bool("GOOGLE_SHEETS_ENABLED", False),
            "credentials_path": get_env("GOOGLE_SHEETS_CREDENTIALS_PATH"),
            "test_cases_sheet_id": get_env("TEST_CASES_SHEET_ID"),
            "test_results_sheet_id": get_env("TEST_RESULTS_SHEET_ID"),
        },
        "notifications": {
            "slack_enabled": get_bool("SLACK_ENABLED", False),
            "slack_webhook_url": get_env("SLACK_WEBHOOK_URL"),
            "email_enabled": get_bool("EMAIL_ENABLED", False),
            "email_smtp_host": get_env("EMAIL_SMTP_HOST"),
            "email_smtp_port": get_int("EMAIL_SMTP_PORT", 587),
            "email_from": get_env("EMAIL_FROM"),
            "email_to": get_env("EMAIL_TO"),
            "email_password": get_env("EMAIL_PASSWORD"),
        },
        "cicd": {
            "environment": get_env("ENVIRONMENT", "local"),
            "ci_mode": get_bool("CI_MODE", False),
            "fail_fast": get_bool("FAIL_FAST", False),
        },
        "performance": {
            "performance_metrics": get_bool("PERFORMANCE_METRICS", False),
            "api_rate_limit": get_int("API_RATE_LIMIT", 60),
            "enable_caching": get_bool("ENABLE_CACHING", False),
        },
        "advanced": {
            "save_execution_data": get_bool("SAVE_EXECUTION_DATA", True),
            "save_screenshots": get_bool("SAVE_SCREENSHOTS", False),
            "sanitize_test_data": get_bool("SANITIZE_TEST_DATA", True),
        },
    }

    # Create and validate configuration
    try:
        config = Config(**config_dict)
        return config
    except Exception as e:
        raise ValueError(f"Configuration validation failed: {e}") from e


# Singleton instance
_config_instance: Optional[Config] = None


def get_config(reload: bool = False) -> Config:
    """
    Get the singleton configuration instance.
    
    Args:
        reload: If True, reload configuration from environment
    
    Returns:
        Config: Configuration object
    
    Example:
        >>> config = get_config()
        >>> print(config.n8n.base_url)
    """
    # pylint: disable=global-statement
    global _config_instance

    if _config_instance is None or reload:
        _config_instance = load_config()

    return _config_instance


def reset_config():
    """Reset the singleton configuration instance. Useful for testing."""
    # pylint: disable=global-statement
    global _config_instance
    _config_instance = None


# Convenience function to check if running in CI
def is_ci() -> bool:
    """
    Check if running in CI environment.
    
    Returns:
        bool: True if running in CI
    """
    # Check common CI environment variables
    ci_vars = ['CI', 'CONTINUOUS_INTEGRATION', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME']
    return any(os.getenv(var) for var in ci_vars) or get_config().cicd.ci_mode


if __name__ == "__main__":
    """
    Test configuration loading.
    Run with: python -m src.config
    """

    print("Loading configuration...")
    try:
        loaded_config = load_config()
        print("✓ Configuration loaded successfully!")
        print("\nConfiguration summary:")
        print(f"  n8n URL: {loaded_config.n8n.base_url}")
        print(f"  Workflow ID: {loaded_config.workflow.workflow_id}")
        print(f"  Log Level: {loaded_config.logging.log_level}")
        print(f"  Test Timeout: {loaded_config.test.test_timeout}s")
        print(f"  Environment: {loaded_config.cicd.environment}")

    except ValueError as e:
        print(f"✗ Configuration error: {e}")
        print("\nPlease check your .env file and ensure all required variables are set:")
        print("  - N8N_BASE_URL")
        print("  - N8N_API_KEY")
        print("  - WORKFLOW_ID")
