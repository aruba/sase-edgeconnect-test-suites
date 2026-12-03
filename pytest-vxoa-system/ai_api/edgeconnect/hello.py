"""
Hello REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: hello

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_host_name_appliance: Get the host name of appliance.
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


def get_host_name_appliance(
    appliance: dict,
) -> dict:
    """
    Get the host name of appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_host_name_appliance(appliance)
    """
    logger.debug(f"get_host_name_appliance(appliance={appliance})")
    
    url = RestURL.HELLO
    
    return applianceGetBySp(url, appliance)