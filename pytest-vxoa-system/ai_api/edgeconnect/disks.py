"""
Disks REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: disks

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_disks_about_this_appliance: Returns disks information about this appliance.
    - add_insert_into_remove_this_appliance: Insert into or remove from this appliance some disk or disks.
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


def get_returns_disks_about_this_appliance(
    appliance: dict,
) -> dict:
    """
    Returns disks information about this appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_disks_about_this_appliance(appliance)
    """
    logger.debug(f"get_returns_disks_about_this_appliance(appliance={appliance})")
    
    url = RestURL.DISKS
    
    return applianceGetBySp(url, appliance)


def add_insert_into_remove_this_appliance(
    appliance: dict,
    id: str,
    operation: str,
) -> dict:
    """
    Insert into or remove from this appliance some disk or disks.
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
        operation: The operation to apply, which can be insert or remove.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_insert_into_remove_this_appliance(appliance, id="value", operation="example")
    """
    logger.debug(f"add_insert_into_remove_this_appliance(appliance={appliance}, id={id})")
    
    url = RestURL.DISKS_ID % (id)
    
    payload = {
        "operation": operation,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_disk(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure disk with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_disk("<redacted-ip>", config)
    """
    logger.info(f"Configuring disk on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_disk is a template - customize for your use case")
    return {}

