"""
Error Handling Utilities
Centralized error handling and recovery
"""
import traceback
from typing import Any, Dict, Optional, Callable
from loguru import logger
from functools import wraps


class APIError(Exception):
    """Base API error class"""
    def __init__(self, message: str, status_code: int = 500, details: Dict = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ConfigurationError(APIError):
    """Configuration related errors"""
    def __init__(self, message: str, details: Dict = None):
        super().__init__(message, 500, details)


class DataCollectionError(APIError):
    """Data collection related errors"""
    def __init__(self, message: str, details: Dict = None):
        super().__init__(message, 503, details)


class ModelError(APIError):
    """Model related errors"""
    def __init__(self, message: str, details: Dict = None):
        super().__init__(message, 500, details)


def safe_execute(
    func: Callable,
    default_return: Any = None,
    error_message: str = "Operation failed",
    log_error: bool = True
) -> Any:
    """Safely execute a function with error handling"""
    try:
        return func()
    except Exception as e:
        if log_error:
            logger.error(f"{error_message}: {str(e)}")
            logger.debug(f"Traceback: {traceback.format_exc()}")
        return default_return


def handle_api_errors(func):
    """Decorator for API error handling"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except APIError:
            # Re-raise API errors as-is
            raise
        except Exception as e:
            logger.error(f"Unexpected error in {func.__name__}: {str(e)}")
            logger.debug(f"Traceback: {traceback.format_exc()}")
            raise APIError(f"Internal server error: {str(e)}")
    return wrapper


def validate_required_params(params: Dict, required_keys: list) -> None:
    """Validate required parameters"""
    missing_keys = [key for key in required_keys if key not in params or params[key] is None]
    if missing_keys:
        raise APIError(
            f"Missing required parameters: {', '.join(missing_keys)}",
            status_code=400
        )


def create_error_response(error: Exception, request_id: str = None) -> Dict:
    """Create standardized error response"""
    if isinstance(error, APIError):
        return {
            "error": {
                "message": error.message,
                "status_code": error.status_code,
                "details": error.details,
                "request_id": request_id
            }
        }
    else:
        return {
            "error": {
                "message": "Internal server error",
                "status_code": 500,
                "details": {"exception": str(error)},
                "request_id": request_id
            }
        }


class HealthChecker:
    """System health checker"""
    
    def __init__(self):
        self.checks = {}
    
    def add_check(self, name: str, check_func: Callable) -> None:
        """Add a health check"""
        self.checks[name] = check_func
    
    def run_checks(self) -> Dict:
        """Run all health checks"""
        results = {}
        overall_healthy = True
        
        for name, check_func in self.checks.items():
            try:
                result = safe_execute(
                    check_func,
                    default_return={"status": "unhealthy", "error": "Check failed"},
                    error_message=f"Health check {name} failed"
                )
                results[name] = result
                if result.get("status") != "healthy":
                    overall_healthy = False
            except Exception as e:
                results[name] = {"status": "unhealthy", "error": str(e)}
                overall_healthy = False
        
        return {
            "overall_status": "healthy" if overall_healthy else "unhealthy",
            "checks": results,
            "timestamp": logger._core.handlers[0]._sink._stream.name if logger._core.handlers else None
        }


# Global health checker instance
health_checker = HealthChecker()


def setup_basic_health_checks():
    """Setup basic health checks"""
    def check_memory():
        import psutil
        memory = psutil.virtual_memory()
        return {
            "status": "healthy" if memory.percent < 90 else "warning",
            "usage_percent": memory.percent,
            "available_mb": memory.available // 1024 // 1024
        }
    
    def check_disk():
        import psutil
        disk = psutil.disk_usage('.')
        return {
            "status": "healthy" if disk.percent < 90 else "warning",
            "usage_percent": disk.percent,
            "free_gb": disk.free // 1024 // 1024 // 1024
        }
    
    health_checker.add_check("memory", check_memory)
    health_checker.add_check("disk", check_disk)
