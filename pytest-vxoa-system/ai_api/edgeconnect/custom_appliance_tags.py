"""
Custom Appliance Tags REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: customApplianceTags

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_users_defined_entries: Gets all users defined entries
    - add_users_defined_entries: add/updates users defined entries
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


def get_users_defined_entries(
    appliance: dict,
) -> dict:
    """
    Gets all users defined entries
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_users_defined_entries(appliance)
    """
    logger.debug(f"get_users_defined_entries(appliance={appliance})")
    
    url = RestURL.CUSTOM_APPLIANCE_TAGS
    
    return applianceGetBySp(url, appliance)


def add_users_defined_entries(
    appliance: dict,
    data: dict,
) -> dict:
    """
    add/updates users defined entries
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_users_defined_entries(appliance)
    """
    logger.debug(f"add_users_defined_entries(appliance={appliance})")
    
    url = RestURL.CUSTOM_APPLIANCE_TAGS
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_customApplianceTag(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure customApplianceTag with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_customApplianceTag("<redacted-ip>", config)
    """
    logger.info(f"Configuring customApplianceTag on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_customApplianceTag is a template - customize for your use case")
    return {}

