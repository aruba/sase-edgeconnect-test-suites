"""
Bypass REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: bypass

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_info_about_current_bypass: Returns info about current bypass mode settings
    - add_toggles_bypass_mode_only_effective: Toggles bypass mode - only effective on NX appliances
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


def get_returns_info_about_current_bypass(
    appliance: dict,
) -> dict:
    """
    Returns info about current bypass mode settings
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_info_about_current_bypass(appliance)
    """
    logger.debug(f"get_returns_info_about_current_bypass(appliance={appliance})")
    
    url = RestURL.BYPASS
    
    return applianceGetBySp(url, appliance)


def add_toggles_bypass_mode_only_effective(
    appliance: dict,
    enable_bypass: bool,
) -> dict:
    """
    Toggles bypass mode - only effective on NX appliances
    
    Args:
        appliance: Appliance dict object with session
        enable_bypass: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_toggles_bypass_mode_only_effective(appliance, enable_bypass=True)
    """
    logger.debug(f"add_toggles_bypass_mode_only_effective(appliance={appliance})")
    
    url = RestURL.BYPASS
    
    payload = {
        "enableBypass": enable_bypass,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_bypas(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure bypas with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_bypas("<redacted-ip>", config)
    """
    logger.info(f"Configuring bypas on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_bypas is a template - customize for your use case")
    return {}

