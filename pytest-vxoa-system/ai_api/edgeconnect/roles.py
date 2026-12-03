"""
Roles REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: Roles

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_roles: Get Roles
    - add_roles: Post Role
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


def get_roles(
    appliance: dict,
) -> dict:
    """
    Get Roles
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_roles(appliance)
    """
    logger.debug(f"get_roles(appliance={appliance})")
    
    url = RestURL.ROLES
    
    return applianceGetBySp(url, appliance)


def add_roles(
    appliance: dict,
    roleindex: str,
    id: int,
    role_str: str,
    gpid: int,
) -> dict:
    """
    Post Role
    
    Args:
        appliance: Appliance dict object with session
        roleindex: Dynamic key: <roleIndex>
        id: Role id
        role_str: Role name
        gpid: GPID
    
    Returns:
        dict: API response
    
    Example:
        >>> add_roles(appliance, id=100, role_str="example")
    """
    logger.debug(f"add_roles(appliance={appliance})")
    
    url = RestURL.ROLES
    
    # Build payload with dynamic key
    data = {
        roleindex: {
            "id": id,
            "role_str": role_str,
            "gpid": gpid,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_Role(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure Role with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_Role("<redacted-ip>", config)
    """
    logger.info(f"Configuring Role on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_Role is a template - customize for your use case")
    return {}

