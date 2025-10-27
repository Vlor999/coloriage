from loguru import logger
from time import time
from functools import wraps


def Timer(level: str = "DEBUG"):
    """Timer decorator for logging execution time."""
    valid_levels = {"TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"}
    if level.upper() not in valid_levels:
        raise ValueError(f"Invalid log level '{level}'")

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time()
            try:
                result = func(*args, **kwargs)
                duration = time() - start
                logger.log(
                    level.upper(), f"{func.__name__} executed in {duration:.3f}s"
                )
                return result
            except Exception as e:
                duration = time() - start
                logger.error(f"{func.__name__} failed after {duration:.3f}s: {e}")
                raise

        return wrapper

    return decorator
