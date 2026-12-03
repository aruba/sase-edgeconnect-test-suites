"""
Users REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: users

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_users: Gets all users details
    - add_used_account: add/updates used account details
    - delete_certain_sessions: Delete certain sessions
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


def get_users(
    appliance: dict,
) -> dict:
    """
    Gets all users details
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_users(appliance)
    """
    logger.debug(f"get_users(appliance={appliance})")
    
    url = RestURL.USERS
    
    return applianceGetBySp(url, appliance)


def add_used_account(
    appliance: dict,
    users: Dict[str, Any],
) -> dict:
    """
    add/updates used account details
    
    Args:
        appliance: Appliance dict object with session
        users: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_used_account(appliance, users={...})
    """
    logger.debug(f"add_used_account(appliance={appliance})")
    
    url = RestURL.USERS
    
    payload = {
        "users": users,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_certain_sessions(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Delete certain sessions
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_certain_sessions(appliance)
    """
    logger.debug(f"delete_certain_sessions(appliance={appliance})")
    
    url = RestURL.USERS_SESSIONS_DELETE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_user(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure user with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_user("<redacted-ip>", config)
    """
    logger.info(f"Configuring user on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_user is a template - customize for your use case")
    return {}

