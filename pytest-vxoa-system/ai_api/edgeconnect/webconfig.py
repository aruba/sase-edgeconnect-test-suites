"""
Webconfig REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: webconfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_web_server_session_management: Gets the web Server Session Management Attributes.
    - modifies_web_server_session_management: Modifies the web Server Session Management Attributes. Must restart nodejs manually.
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


def get_web_server_session_management(
    appliance: dict,
) -> dict:
    """
    Gets the web Server Session Management Attributes.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_web_server_session_management(appliance)
    """
    logger.debug(f"get_web_server_session_management(appliance={appliance})")
    
    url = RestURL.WEB_CONFIG
    
    return applianceGetBySp(url, appliance)


def modifies_web_server_session_management(
    appliance: dict,
    http: Dict[str, Any],
    https: Dict[str, Any],
    session_max: int = 0,
    session_timeout: int = 0,
    proxy: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modifies the web Server Session Management Attributes. Must restart nodejs manually.
    
    Args:
        appliance: Appliance dict object with session
        http: No description
        https: No description
        session_max: specifies the maximum number of session allowed
        session_timeout: specifies the automatic session invalidate time in minutes 
        proxy: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modifies_web_server_session_management(appliance, http={...}, https={...})
    """
    logger.debug(f"modifies_web_server_session_management(appliance={appliance})")
    
    url = RestURL.WEB_CONFIG
    
    payload = {
        "http": http,
        "https": https,
        "session_max": session_max,
        "session_timeout": session_timeout,
        "proxy": proxy,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_webconfig(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure webconfig with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_webconfig("<redacted-ip>", config)
    """
    logger.info(f"Configuring webconfig on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_webconfig is a template - customize for your use case")
    return {}

