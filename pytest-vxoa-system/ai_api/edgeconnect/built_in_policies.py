"""
Built In Policies REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: builtInPolicies

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_built_policies: Get current built-in policies
    - get_current_map: Get current ha map
    - update_current_built_policies: Update current built-in policies
    - delete_multiple_haMap: Delete multiple rules from multiple maps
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


def get_current_built_policies(
    appliance: dict,
) -> dict:
    """
    Get current built-in policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_built_policies(appliance)
    """
    logger.debug(f"get_current_built_policies(appliance={appliance})")
    
    url = RestURL.SA_MAP
    
    return applianceGetBySp(url, appliance)


def get_current_map(
    appliance: dict,
) -> dict:
    """
    Get current ha map
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_map(appliance)
    """
    logger.debug(f"get_current_map(appliance={appliance})")
    
    url = RestURL.HA_MAP_CONFIG
    
    return applianceGetBySp(url, appliance)


def update_current_built_policies(
    appliance: dict,
    data: Dict[str, Any],
) -> dict:
    """
    Update current built-in policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> update_current_built_policies(appliance, data={...})
    """
    logger.debug(f"update_current_built_policies(appliance={appliance})")
    
    url = RestURL.HA_MAP_CONFIG
    
    payload = {
        "data": data,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_haMap(
    appliance: dict,
    ha_map: Dict[str, Any],
) -> dict:
    """
    Delete multiple rules from multiple maps
    
    Args:
        appliance: Appliance dict object with session
        ha_map: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_haMap(appliance, ha_map={...})
    """
    logger.debug(f"delete_multiple_haMap(appliance={appliance})")
    
    url = RestURL.HA_MAP_DELETE_MULTIPLE
    
    payload = {
        "ha_map": ha_map,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_builtInPolicie(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure builtInPolicie with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_builtInPolicie("<redacted-ip>", config)
    """
    logger.info(f"Configuring builtInPolicie on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_builtInPolicie is a template - customize for your use case")
    return {}

