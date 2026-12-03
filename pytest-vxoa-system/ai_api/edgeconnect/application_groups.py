"""
Application Groups REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: applicationGroups

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_user_groups: Gets all user groups
    - add_group: add/updates the details of group(s)
    - delete_group_name: Delete group by name
    - get_specific_group_name: Get a specific group by name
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


def get_user_groups(
    appliance: dict,
) -> dict:
    """
    Gets all user groups
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_user_groups(appliance)
    """
    logger.debug(f"get_user_groups(appliance={appliance})")
    
    url = RestURL.USER_APP_GROUPS
    
    return applianceGetBySp(url, appliance)


def add_group(
    appliance: dict,
    data: Optional[Dict[str, Any]] = None,
    options: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    add/updates the details of group(s)
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_group(appliance)
    """
    logger.debug(f"add_group(appliance={appliance})")
    
    url = RestURL.USER_APP_GROUPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_group_name(
    appliance: dict,
    group_name: str,
) -> dict:
    """
    Delete group by name
    
    Args:
        appliance: Appliance dict object with session
        group_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_group_name(appliance, group_name="value")
    """
    logger.debug(f"delete_group_name(appliance={appliance}, group_name={group_name})")
    
    url = RestURL.USER_APP_GROUPS_GROUP_NAME % (group_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_specific_group_name(
    appliance: dict,
    group_name: str,
) -> dict:
    """
    Get a specific group by name
    
    Args:
        appliance: Appliance dict object with session
        group_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_group_name(appliance, group_name="value")
    """
    logger.debug(f"get_specific_group_name(appliance={appliance}, group_name={group_name})")
    
    url = RestURL.USER_APP_GROUPS_GROUP_NAME % (group_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_applicationGroup(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure applicationGroup with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_applicationGroup("<redacted-ip>", config)
    """
    logger.info(f"Configuring applicationGroup on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_applicationGroup is a template - customize for your use case")
    return {}

