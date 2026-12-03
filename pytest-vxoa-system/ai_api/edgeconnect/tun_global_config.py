"""
Tun Global Config REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: tunGlobalConfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_global_tunnel: Get the current global configuration for tunnel
    - update_current_global_tunnel: Update the current global configuration for tunnel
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


def get_current_global_tunnel(
    appliance: dict,
) -> dict:
    """
    Get the current global configuration for tunnel
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_global_tunnel(appliance)
    """
    logger.debug(f"get_current_global_tunnel(appliance={appliance})")
    
    url = RestURL.TUN_GLOBAL_CONFIG
    
    return applianceGetBySp(url, appliance)


def update_current_global_tunnel(
    appliance: dict,
    ipsec_natt_keepalive: int = 0,
) -> dict:
    """
    Update the current global configuration for tunnel
    
    Args:
        appliance: Appliance dict object with session
        ipsec_natt_keepalive: NAT-T keep alive time in seconds, range from 0 to 65535
    
    Returns:
        dict: API response
    
    Example:
        >>> update_current_global_tunnel(appliance)
    """
    logger.debug(f"update_current_global_tunnel(appliance={appliance})")
    
    url = RestURL.TUN_GLOBAL_CONFIG
    
    payload = {
        "ipsec_natt_keepalive": ipsec_natt_keepalive,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_tunGlobalConfig(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure tunGlobalConfig with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_tunGlobalConfig("<redacted-ip>", config)
    """
    logger.info(f"Configuring tunGlobalConfig on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_tunGlobalConfig is a template - customize for your use case")
    return {}

