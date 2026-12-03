"""
Ip Allow List REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: ipAllowList

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_remote_allow_allowed_not: Returns if Remote IP Allow Allowed or not.
    - get_returns_allow_list_appliance: Returns IP Allow List on appliance
    - add_allow_list: IP Allow List Details.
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


def get_returns_remote_allow_allowed_not(
    appliance: dict,
) -> dict:
    """
    Returns if Remote IP Allow Allowed or not.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_remote_allow_allowed_not(appliance)
    """
    logger.debug(f"get_returns_remote_allow_allowed_not(appliance={appliance})")
    
    url = RestURL.IS_REMOTE_IP_ALLOWED
    
    return applianceGetBySp(url, appliance)


def get_returns_allow_list_appliance(
    appliance: dict,
) -> dict:
    """
    Returns IP Allow List on appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_allow_list_appliance(appliance)
    """
    logger.debug(f"get_returns_allow_list_appliance(appliance={appliance})")
    
    url = RestURL.IP_ALLOW_LIST
    
    return applianceGetBySp(url, appliance)


def add_allow_list(
    appliance: dict,
    enable: bool = False,
    ip: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    IP Allow List Details.
    
    Args:
        appliance: Appliance dict object with session
        enable: Enable feature
        ip: List of Ips
    
    Returns:
        dict: API response
    
    Example:
        >>> add_allow_list(appliance, enable=True)
    """
    logger.debug(f"add_allow_list(appliance={appliance})")
    
    url = RestURL.IP_ALLOW_LIST
    
    payload = {
        "enable": enable,
        "ip": ip,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_ipAllowList(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure ipAllowList with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_ipAllowList("<redacted-ip>", config)
    """
    logger.info(f"Configuring ipAllowList on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_ipAllowList is a template - customize for your use case")
    return {}

