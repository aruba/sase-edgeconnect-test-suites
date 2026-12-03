"""
Oto Spec REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: otoSpec

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - set_oto_tunnel_config: set OTO tunnel config
    - remove_all_oto: Delete all OTO tunnels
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


def set_oto_tunnel_config(
    appliance: dict,
    data: dict,
) -> dict:
    """
    set OTO tunnel config
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> set_oto_tunnel_config(appliance)
    """
    logger.debug(f"set_oto_tunnel_config(appliance={appliance})")
    
    url = RestURL.OTO_SPEC
    
    
    return appliancePostBySp(url, data, appliance)


def remove_all_oto(
    appliance: dict,
) -> dict:
    """
    Delete all OTO tunnels
    
    
    Returns:
        dict: API response
    
    Example:
        >>> remove_all_oto(appliance)
    """
    logger.debug(f"remove_all_oto(appliance={appliance})")
    
    url = RestURL.OTO_REMOVE_ALL
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_otoSpec(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure otoSpec with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_otoSpec("<redacted-ip>", config)
    """
    logger.info(f"Configuring otoSpec on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_otoSpec is a template - customize for your use case")
    return {}

