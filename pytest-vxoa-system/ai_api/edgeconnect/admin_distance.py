"""
Admin Distance REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: adminDistance

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_admin_distance_config_current: Get the admin distance config of current appliance.
    - modify_admin_distance_config_current: Modify the admin distance config of current appliance.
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


def get_admin_distance_config_current(
    appliance: dict,
) -> dict:
    """
    Get the admin distance config of current appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_admin_distance_config_current(appliance)
    """
    logger.debug(f"get_admin_distance_config_current(appliance={appliance})")
    
    url = RestURL.ADMIN_DISTANCE
    
    return applianceGetBySp(url, appliance)


def modify_admin_distance_config_current(
    appliance: dict,
    bgp_br: int,
    bgp_pe: int,
    bgp_tr: int,
    local: int,
    sub_shared: int,
    sub_shared_bgp: int,
) -> dict:
    """
    Modify the admin distance config of current appliance.
    
    Args:
        appliance: Appliance dict object with session
        bgp_br: value of BGP Branch
        bgp_pe: value of BGP PE
        bgp_tr: value of BGP Transit
        local: value of Local
        sub_shared: value of Subnet Shared
        sub_shared_bgp: value of BGP Shared
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_admin_distance_config_current(appliance, bgp_br=100, bgp_pe=100)
    """
    logger.debug(f"modify_admin_distance_config_current(appliance={appliance})")
    
    url = RestURL.ADMIN_DISTANCE
    
    payload = {
        "bgp_br": bgp_br,
        "bgp_pe": bgp_pe,
        "bgp_tr": bgp_tr,
        "local": local,
        "sub_shared": sub_shared,
        "sub_shared_bgp": sub_shared_bgp,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_adminDistance(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure adminDistance with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_adminDistance("<redacted-ip>", config)
    """
    logger.info(f"Configuring adminDistance on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_adminDistance is a template - customize for your use case")
    return {}

