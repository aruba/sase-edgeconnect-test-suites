"""
Log Viewer REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: logViewer

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_date_range_specified_type: Get date range of the specified type log file
    - get_certain_type_log_file: Get a certain type of log file content.
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_date_range_specified_type(
    appliance: dict,
    log_type: str,
) -> dict:
    """
    Get date range of the specified type log file
    
    Args:
        appliance: Appliance dict object with session
        log_type: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_date_range_specified_type(appliance, log_type="value")
    """
    logger.debug(f"get_date_range_specified_type(appliance={appliance}, log_type={log_type})")
    
    url = RestURL.LOG_VIEWER_DATE_RANGE_LOG_TYPE % (log_type)
    
    return applianceGetBySp(url, appliance)


def get_certain_type_log_file(
    appliance: dict,
    log_type: str,
    date: str,
    lines: str,
) -> dict:
    """
    Get a certain type of log file content.
    
    Args:
        appliance: Appliance dict object with session
        log_type: Path parameter
        date: Path parameter
        lines: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_certain_type_log_file(appliance, log_type="value", date="value", lines="value")
    """
    logger.debug(f"get_certain_type_log_file(appliance={appliance}, log_type={log_type}, date={date}, lines={lines})")
    
    url = RestURL.LOG_VIEWER_LOG_TYPE_DATE_LINES % (log_type, date, lines)
    
    return applianceGetBySp(url, appliance)