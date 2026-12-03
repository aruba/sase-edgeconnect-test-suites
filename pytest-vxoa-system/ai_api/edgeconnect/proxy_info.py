"""
Proxy Info REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: proxyInfo

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_proxy_appliance: Get Proxy information of the appliance.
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


def get_proxy_appliance(
    appliance: dict,
) -> dict:
    """
    Get Proxy information of the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_proxy_appliance(appliance)
    """
    logger.debug(f"get_proxy_appliance(appliance={appliance})")
    
    url = RestURL.PROXY_INFO
    
    return applianceGetBySp(url, appliance)