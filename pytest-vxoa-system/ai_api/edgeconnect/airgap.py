"""
Airgap REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: airgap

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_whether_not_air_gap: Returns whether or not Air-gap mode is enabled on appliance
    - add_enable_disable_air_gap_mode: Enable or disable Air-gap mode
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


def get_returns_whether_not_air_gap(
    appliance: dict,
) -> dict:
    """
    Returns whether or not Air-gap mode is enabled on appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_whether_not_air_gap(appliance)
    """
    logger.debug(f"get_returns_whether_not_air_gap(appliance={appliance})")
    
    url = RestURL.AIR_GAP_ENABLE
    
    return applianceGetBySp(url, appliance)


def add_enable_disable_air_gap_mode(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Enable or disable Air-gap mode
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_enable_disable_air_gap_mode(appliance)
    """
    logger.debug(f"add_enable_disable_air_gap_mode(appliance={appliance})")
    
    url = RestURL.AIR_GAP_ENABLE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_airgap(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure airgap with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_airgap("<redacted-ip>", config)
    """
    logger.info(f"Configuring airgap on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_airgap is a template - customize for your use case")
    return {}

