"""
Authentication REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: authentication

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_authentication_order_and: Get the current authentication order and authorization information for your appliance.
    - modify_authentication_order_and_authorization: Modify authentication order and authorization information for your appliance.
    - get_current_radius_server_configured: Get the current RADIUS server settings configured for your appliance.
    - modify_radius_server_your_appliance: Modify RADIUS server settings for your appliance.
    - get_current_tacacs_server_configured: Get the current TACACS+ server settings configured for your appliance.
    - modify_tacacs_server_your_appliance: Modify TACACS server settings for your appliance.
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


def get_current_authentication_order_and(
    appliance: dict,
) -> dict:
    """
    Get the current authentication order and authorization information for your appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_authentication_order_and(appliance)
    """
    logger.debug(f"get_current_authentication_order_and(appliance={appliance})")
    
    url = RestURL.AUTHENTICATION
    
    return applianceGetBySp(url, appliance)


def modify_authentication_order_and_authorization(
    appliance: dict,
    aaa: Dict[str, Any],
    radius: Dict[str, Any],
    tacacs: Dict[str, Any],
) -> dict:
    """
    Modify authentication order and authorization information for your appliance.
    
    Args:
        appliance: Appliance dict object with session
        aaa: Details of default user and order of authorization
        radius: No description
        tacacs: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_authentication_order_and_authorization(appliance, aaa={...}, radius={...})
    """
    logger.debug(f"modify_authentication_order_and_authorization(appliance={appliance})")
    
    url = RestURL.AUTHENTICATION
    
    payload = {
        "aaa": aaa,
        "radius": radius,
        "tacacs": tacacs,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_current_radius_server_configured(
    appliance: dict,
) -> dict:
    """
    Get the current RADIUS server settings configured for your appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_radius_server_configured(appliance)
    """
    logger.debug(f"get_current_radius_server_configured(appliance={appliance})")
    
    url = RestURL.RADIUS
    
    return applianceGetBySp(url, appliance)


def modify_radius_server_your_appliance(
    appliance: dict,
    server: Dict[str, Any],
) -> dict:
    """
    Modify RADIUS server settings for your appliance.
    
    Args:
        appliance: Appliance dict object with session
        server: You can add a maximum of three RADIUS servers.
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_radius_server_your_appliance(appliance, server={...})
    """
    logger.debug(f"modify_radius_server_your_appliance(appliance={appliance})")
    
    url = RestURL.RADIUS
    
    payload = {
        "server": server,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_current_tacacs_server_configured(
    appliance: dict,
) -> dict:
    """
    Get the current TACACS+ server settings configured for your appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_tacacs_server_configured(appliance)
    """
    logger.debug(f"get_current_tacacs_server_configured(appliance={appliance})")
    
    url = RestURL.TACACS
    
    return applianceGetBySp(url, appliance)


def modify_tacacs_server_your_appliance(
    appliance: dict,
    server: Dict[str, Any],
) -> dict:
    """
    Modify TACACS server settings for your appliance.
    
    Args:
        appliance: Appliance dict object with session
        server: You can add a maximum of three TACACS servers.
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_tacacs_server_your_appliance(appliance, server={...})
    """
    logger.debug(f"modify_tacacs_server_your_appliance(appliance={appliance})")
    
    url = RestURL.TACACS
    
    payload = {
        "server": server,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_authentication(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure authentication with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_authentication("<redacted-ip>", config)
    """
    logger.info(f"Configuring authentication on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_authentication is a template - customize for your use case")
    return {}

