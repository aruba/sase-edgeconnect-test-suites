"""
Vrrp REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: vrrp

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_list_vrrp_instances_configured: Get a list of VRRP instances configured on this appliance
    - add_modify_vrrp_instances_this: Add/Modify VRRP instances on this appliance
    - add_modify_vrrp_instances_this_post: Add/Modify VRRP instances on this appliance from Orchestrator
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


def get_list_vrrp_instances_configured(
    appliance: dict,
) -> dict:
    """
    Get a list of VRRP instances configured on this appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_vrrp_instances_configured(appliance)
    """
    logger.debug(f"get_list_vrrp_instances_configured(appliance={appliance})")
    
    url = RestURL.VRRP
    
    return applianceGetBySp(url, appliance)


def add_modify_vrrp_instances_this(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Add/Modify VRRP instances on this appliance
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_modify_vrrp_instances_this(appliance)
    """
    logger.debug(f"add_modify_vrrp_instances_this(appliance={appliance})")
    
    url = RestURL.VRRP
    
    
    return appliancePostBySp(url, data, appliance)


def add_modify_vrrp_instances_this_post(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Add/Modify VRRP instances on this appliance from Orchestrator
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_modify_vrrp_instances_this_post(appliance)
    """
    logger.debug(f"add_modify_vrrp_instances_this_post(appliance={appliance})")
    
    url = RestURL.VRRP_TEMPLATE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_vrrp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure vrrp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_vrrp("<redacted-ip>", config)
    """
    logger.info(f"Configuring vrrp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_vrrp is a template - customize for your use case")
    return {}

