"""
Glcp REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: glcp

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_hpe_service: Get HPE service configuration
    - modify_hpe_service: Modify HPE service configuration
    - get_hpe_service_get: Get HPE service configuration
    - modify_hpe_service_post: Modify HPE service configuration
    - get_current_state_hpe_service: Get current state for HPE service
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


def get_hpe_service(
    appliance: dict,
) -> dict:
    """
    Get HPE service configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hpe_service(appliance)
    """
    logger.debug(f"get_hpe_service(appliance={appliance})")
    
    url = RestURL.HPE_SERVICE_ENABLE
    
    return applianceGetBySp(url, appliance)


def modify_hpe_service(
    appliance: dict,
    enable: bool = False,
) -> dict:
    """
    Modify HPE service configuration
    
    Args:
        appliance: Appliance dict object with session
        enable: Enable/disable HPE service
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_hpe_service(appliance, enable=True)
    """
    logger.debug(f"modify_hpe_service(appliance={appliance})")
    
    url = RestURL.HPE_SERVICE_ENABLE
    
    payload = {
        "enable": enable,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_hpe_service_get(
    appliance: dict,
) -> dict:
    """
    Get HPE service configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hpe_service_get(appliance)
    """
    logger.debug(f"get_hpe_service_get(appliance={appliance})")
    
    url = RestURL.HPE_SERVICE_CONFIG
    
    return applianceGetBySp(url, appliance)


def modify_hpe_service_post(
    appliance: dict,
    zone_id: int = 0,
    fallback_role: int = 0,
) -> dict:
    """
    Modify HPE service configuration
    
    Args:
        appliance: Appliance dict object with session
        zone_id: Unified Fabric zone id.
        fallback_role: Unified Fabric fallback role id.
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_hpe_service_post(appliance)
    """
    logger.debug(f"modify_hpe_service_post(appliance={appliance})")
    
    url = RestURL.HPE_SERVICE_CONFIG
    
    payload = {
        "zoneId": zone_id,
        "fallbackRole": fallback_role,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_current_state_hpe_service(
    appliance: dict,
) -> dict:
    """
    Get current state for HPE service
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_state_hpe_service(appliance)
    """
    logger.debug(f"get_current_state_hpe_service(appliance={appliance})")
    
    url = RestURL.HPE_SERVICE_STATUS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_glcp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure glcp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_glcp("<redacted-ip>", config)
    """
    logger.info(f"Configuring glcp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_glcp is a template - customize for your use case")
    return {}

