"""
Built In Apps REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: builtInApps

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_built_applications: Returns built-in applications
    - get_returns_built_applications_along_with: Returns built-in applications along with their ports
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


def get_returns_built_applications(
    appliance: dict,
) -> dict:
    """
    Returns built-in applications
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_built_applications(appliance)
    """
    logger.debug(f"get_returns_built_applications(appliance={appliance})")
    
    url = RestURL.BUILTIN_APPS
    
    return applianceGetBySp(url, appliance)


def get_returns_built_applications_along_with(
    appliance: dict,
) -> dict:
    """
    Returns built-in applications along with their ports
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_built_applications_along_with(appliance)
    """
    logger.debug(f"get_returns_built_applications_along_with(appliance={appliance})")
    
    url = RestURL.BUILTIN_APPS_PORTS
    
    return applianceGetBySp(url, appliance)