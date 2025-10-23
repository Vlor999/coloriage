from loguru import logger
from time import time


def Timer(level: str = "DEBUG"):
    """Timer decorator that measures and logs function execution time.

    Args:
        level (str): Log level for timing information. Must be one of:
                    'TRACE', 'DEBUG', 'INFO', 'SUCCESS', 'WARNING', 'ERROR', 'CRITICAL'.
                    Defaults to 'DEBUG'.

    Returns:
        Callable: Decorator function that wraps the original function with timing.

    Raises:
        ValueError: If the provided log level is not valid.

    Examples:
        Default usage:
        >>> @Timer()
        >>> def my_function():
        ...     pass

        With custom log level:
        >>> @Timer(level="INFO")
        >>> def important_function():
        ...     pass
    """
    # Validate log level
    valid_levels = {"TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"}
    if level.upper() not in valid_levels:
        raise ValueError(
            f"Invalid log level '{level}'. Must be one of: {', '.join(valid_levels)}"
        )

    def in_Timer(func):
        def wrapper(*args, **kwargs):
            start = time()
            try:
                result = func(*args, **kwargs)
                end = time()
                logger.log(
                    level.upper(), f"{func.__name__} executed in {(end - start):.3f}s"
                )
                return result
            except Exception as e:
                end = time()
                logger.log(
                    "ERROR",
                    f"{func.__name__} failed after {(end - start):.3f}s: {str(e)}",
                )
                raise

        return wrapper

    return in_Timer
