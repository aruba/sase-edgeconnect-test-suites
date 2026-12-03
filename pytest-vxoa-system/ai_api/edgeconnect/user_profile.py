"""
User Profile REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: UserProfile

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_role_options: Get Role Options
    - add_post_role_options: Post Role Options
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


def get_role_options(
    appliance: dict,
) -> dict:
    """
    Get Role Options
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_role_options(appliance)
    """
    logger.debug(f"get_role_options(appliance={appliance})")
    
    url = RestURL.USER_PROFILE_OPTIONS
    
    return applianceGetBySp(url, appliance)


def add_post_role_options(
    appliance: dict,
    allow_unknown_dest_role: bool = False,
) -> dict:
    """
    Post Role Options
    
    Args:
        appliance: Appliance dict object with session
        allow_unknown_dest_role: Allow unknown destination role
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_role_options(appliance, allow_unknown_dest_role=True)
    """
    logger.debug(f"add_post_role_options(appliance={appliance})")
    
    url = RestURL.USER_PROFILE_OPTIONS
    
    payload = {
        "allowUnknownDestRole": allow_unknown_dest_role,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_UserProfile(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure UserProfile with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_UserProfile("<redacted-ip>", config)
    """
    logger.info(f"Configuring UserProfile on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_UserProfile is a template - customize for your use case")
    return {}

